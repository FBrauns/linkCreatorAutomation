import asyncio
import os
from datetime import datetime
from typing import Optional, Dict
from playwright.async_api import async_playwright, Page, Browser

from src.config.settings import Settings
from src.utils.logger import app_logger
from src.utils.helpers import parse_date_time, safe_sleep, sanitize_filename


class ZoomAutomationService:
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.is_logged_in = False

    async def initialize(self):
        """Inicializa o browser Playwright"""
        try:
            playwright = await async_playwright().start()

            self.browser = await playwright.chromium.launch(
                headless=Settings.HEADLESS_MODE,
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-security',
                    '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                ]
            )

            self.page = await self.browser.new_page()

            # Configurações da página
            await self.page.set_viewport_size({"width": 1920, "height": 1080})

            app_logger.info("Browser Playwright inicializado com sucesso")

        except Exception as e:
            app_logger.error(f"Erro ao inicializar browser: {e}")
            raise

    async def close(self):
        """Fecha o browser"""
        try:
            if self.page:
                await self.page.close()
            if self.browser:
                await self.browser.close()
            app_logger.info("Browser fechado com sucesso")
        except Exception as e:
            app_logger.error(f"Erro ao fechar browser: {e}")

    async def login(self, email: str, password: str) -> bool:
        """
        Faz login no Zoom

        Args:
            email: Email do usuário
            password: Senha do usuário

        Returns:
            True se login bem-sucedido, False caso contrário
        """
        try:
            app_logger.info("Iniciando login no Zoom")

            # Navega para página de login
            await self.page.goto('https://zoom.us/signin', wait_until='networkidle')

            # Verifica se já está logado
            if await self._check_if_logged_in():
                app_logger.info("Usuário já está logado")
                self.is_logged_in = True
                return True

            # Preenche email
            email_input = self.page.locator('input[type="email"], input[id*="email"], input[name*="email"]')
            await email_input.wait_for(timeout=10000)
            await email_input.fill(email)

            # Preenche senha
            password_input = self.page.locator('input[type="password"], input[id*="password"], input[name*="password"]')
            await password_input.wait_for(timeout=10000)
            await password_input.fill(password)

            # Clica no botão de login
            login_button = self.page.locator('button[type="submit"], input[type="submit"], button:has-text("Sign In"), button:has-text("Entrar")')
            await login_button.click()

            # Aguarda redirecionamento ou erro
            await self.page.wait_for_timeout(3000)

            # Verifica se login foi bem-sucedido
            if await self._check_if_logged_in():
                app_logger.info("Login realizado com sucesso")
                self.is_logged_in = True
                return True
            else:
                # Verifica se há mensagem de erro
                error_elements = await self.page.query_selector_all('.error, .alert, [role="alert"]')
                if error_elements:
                    error_text = await error_elements[0].text_content()
                    app_logger.error(f"Erro no login: {error_text}")
                else:
                    app_logger.error("Login falhou - razão desconhecida")

                await self._take_screenshot("login_error")
                return False

        except Exception as e:
            app_logger.error(f"Erro durante login: {e}")
            await self._take_screenshot("login_exception")
            return False

    async def _check_if_logged_in(self) -> bool:
        """Verifica se o usuário está logado"""
        try:
            # Aguarda um pouco para a página carregar
            await self.page.wait_for_timeout(2000)

            # Procura por elementos que indicam que está logado
            logged_in_indicators = [
                '.zm-menu-user',  # Menu do usuário
                '[data-testid="user-menu"]',  # Menu do usuário (novo)
                'button:has-text("Host a Meeting")',  # Botão de host
                'button:has-text("Hospedar Reunião")',  # Botão de host (PT)
                '.zm-nav-user',  # Navegação do usuário
            ]

            for indicator in logged_in_indicators:
                try:
                    element = await self.page.wait_for_selector(indicator, timeout=3000)
                    if element:
                        return True
                except:
                    continue

            # Verifica URL atual
            current_url = self.page.url
            if 'zoom.us/profile' in current_url or 'zoom.us/meeting' in current_url:
                return True

            return False

        except Exception as e:
            app_logger.warning(f"Erro ao verificar login: {e}")
            return False

    async def create_meeting(self, meeting_data: Dict) -> Optional[str]:
        """
        Cria uma reunião no Zoom

        Args:
            meeting_data: Dicionário com dados da reunião

        Returns:
            URL da reunião criada ou None se erro
        """
        try:
            app_logger.info(f"Criando reunião: {meeting_data['nome_aula']}")

            if not self.is_logged_in:
                app_logger.error("Usuário não está logado")
                return None

            # Navega para página de agendamento
            await self.page.goto('https://zoom.us/meeting/schedule', wait_until='networkidle')

            # Aguarda formulário carregar
            await self.page.wait_for_timeout(2000)

            # Preenche título da reunião
            topic_input = self.page.locator('input[id*="topic"], input[name*="topic"], input[placeholder*="Topic"]')
            await topic_input.wait_for(timeout=10000)
            await topic_input.fill(meeting_data['nome_aula'])

            # Parse da data e hora
            meeting_datetime = parse_date_time(meeting_data['data'], meeting_data['horario'])
            if not meeting_datetime:
                app_logger.error(f"Data/hora inválida: {meeting_data['data']} {meeting_data['horario']}")
                return None

            # Configura data
            await self._set_meeting_date(meeting_datetime)

            # Configura hora
            await self._set_meeting_time(meeting_datetime)

            # Configura duração
            await self._set_meeting_duration(meeting_data['duracao'])

            # Configurações adicionais
            await self._configure_meeting_settings()

            # Salva a reunião
            save_button = self.page.locator('button:has-text("Save"), button:has-text("Salvar"), button[type="submit"]')
            await save_button.click()

            # Aguarda redirecionamento
            await self.page.wait_for_timeout(3000)

            # Captura URL da reunião
            meeting_url = await self._extract_meeting_url()

            if meeting_url:
                app_logger.info(f"Reunião criada com sucesso: {meeting_url}")
                return meeting_url
            else:
                app_logger.error("Não foi possível capturar URL da reunião")
                await self._take_screenshot("meeting_creation_failed")
                return None

        except Exception as e:
            app_logger.error(f"Erro ao criar reunião: {e}")
            await self._take_screenshot("meeting_creation_error")
            return None

    async def _set_meeting_date(self, meeting_datetime: datetime):
        """Define a data da reunião"""
        try:
            # Procura por campo de data
            date_selectors = [
                'input[type="date"]',
                'input[id*="date"]',
                'input[name*="date"]',
                '.datepicker input'
            ]

            for selector in date_selectors:
                try:
                    date_input = await self.page.wait_for_selector(selector, timeout=3000)
                    if date_input:
                        # Formata data para o padrão do input
                        date_str = meeting_datetime.strftime('%Y-%m-%d')
                        await date_input.fill(date_str)
                        break
                except:
                    continue

        except Exception as e:
            app_logger.warning(f"Erro ao definir data: {e}")

    async def _set_meeting_time(self, meeting_datetime: datetime):
        """Define a hora da reunião"""
        try:
            # Procura por campo de hora
            time_selectors = [
                'input[type="time"]',
                'input[id*="time"]',
                'input[name*="time"]',
                'select[id*="hour"]',
                'select[id*="minute"]'
            ]

            for selector in time_selectors:
                try:
                    time_input = await self.page.wait_for_selector(selector, timeout=3000)
                    if time_input and 'time' in selector:
                        # Formata hora para o padrão do input
                        time_str = meeting_datetime.strftime('%H:%M')
                        await time_input.fill(time_str)
                        break
                except:
                    continue

        except Exception as e:
            app_logger.warning(f"Erro ao definir hora: {e}")

    async def _set_meeting_duration(self, duration_str: str):
        """Define a duração da reunião"""
        try:
            # Converte duração para minutos
            duration_minutes = int(duration_str) if duration_str.isdigit() else 60

            # Procura por campo de duração
            duration_selectors = [
                'select[id*="duration"]',
                'input[id*="duration"]',
                'select[name*="duration"]'
            ]

            for selector in duration_selectors:
                try:
                    duration_input = await self.page.wait_for_selector(selector, timeout=3000)
                    if duration_input:
                        if 'select' in selector:
                            # Para select, procura pela opção mais próxima
                            await duration_input.select_option(str(duration_minutes))
                        else:
                            # Para input, preenche diretamente
                            await duration_input.fill(str(duration_minutes))
                        break
                except:
                    continue

        except Exception as e:
            app_logger.warning(f"Erro ao definir duração: {e}")

    async def _configure_meeting_settings(self):
        """Configura opções adicionais da reunião"""
        try:
            # Habilita senha automática (se disponível)
            password_checkbox = self.page.locator('input[type="checkbox"][id*="password"], input[type="checkbox"][name*="password"]')
            if await password_checkbox.count() > 0:
                await password_checkbox.check()

            # Habilita sala de espera (se disponível)
            waiting_room_checkbox = self.page.locator('input[type="checkbox"][id*="waiting"], input[type="checkbox"][name*="waiting"]')
            if await waiting_room_checkbox.count() > 0:
                await waiting_room_checkbox.check()

        except Exception as e:
            app_logger.warning(f"Erro ao configurar opções da reunião: {e}")

    async def _extract_meeting_url(self) -> Optional[str]:
        """Extrai a URL da reunião criada"""
        try:
            # Aguarda página carregar
            await self.page.wait_for_timeout(2000)

            # Procura por elementos que contém a URL
            url_selectors = [
                'input[value*="zoom.us/j/"]',
                'a[href*="zoom.us/j/"]',
                'input[readonly][value*="zoom.us"]',
                '.meeting-url input',
                '.invite-link input'
            ]

            for selector in url_selectors:
                try:
                    element = await self.page.wait_for_selector(selector, timeout=5000)
                    if element:
                        if 'input' in selector:
                            url = await element.get_attribute('value')
                        else:
                            url = await element.get_attribute('href')

                        if url and 'zoom.us' in url:
                            return url
                except:
                    continue

            # Se não encontrou, procura no texto da página
            page_content = await self.page.content()
            import re
            url_pattern = r'https?://[a-zA-Z0-9.-]*zoom\.us/j/\d+'
            match = re.search(url_pattern, page_content)
            if match:
                return match.group(0)

            return None

        except Exception as e:
            app_logger.error(f"Erro ao extrair URL da reunião: {e}")
            return None

    async def _take_screenshot(self, name: str):
        """Tira screenshot para debug"""
        try:
            if Settings.SCREENSHOTS_ON_ERROR and self.page:
                # Cria diretório de screenshots se não existir
                screenshots_dir = "./screenshots"
                if not os.path.exists(screenshots_dir):
                    os.makedirs(screenshots_dir)

                # Nome do arquivo com timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{sanitize_filename(name)}_{timestamp}.png"
                filepath = os.path.join(screenshots_dir, filename)

                await self.page.screenshot(path=filepath, full_page=True)
                app_logger.info(f"Screenshot salvo: {filepath}")

        except Exception as e:
            app_logger.warning(f"Erro ao tirar screenshot: {e}")

    async def check_zoom_status(self) -> Dict[str, bool]:
        """
        Verifica status do Zoom

        Returns:
            Dicionário com status de conectividade
        """
        try:
            # Testa acesso ao zoom.us
            await self.page.goto('https://zoom.us', wait_until='networkidle')
            zoom_accessible = True

            # Verifica se está logado
            logged_in = await self._check_if_logged_in()

            return {
                'zoom_accessible': zoom_accessible,
                'logged_in': logged_in,
                'browser_ready': self.page is not None
            }

        except Exception as e:
            app_logger.error(f"Erro ao verificar status do Zoom: {e}")
            return {
                'zoom_accessible': False,
                'logged_in': False,
                'browser_ready': self.page is not None
            }