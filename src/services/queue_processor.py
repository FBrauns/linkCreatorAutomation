import asyncio
from typing import List, Dict, Callable, Optional
from datetime import datetime
import threading
import time

from src.services.google_sheets_service import GoogleSheetsService
from src.services.zoom_automation_service import ZoomAutomationService
from src.config.settings import Settings
from src.utils.logger import app_logger
from src.utils.helpers import retry_with_backoff, safe_sleep, parse_date_time, is_future_datetime


class QueueProcessor:
    def __init__(self):
        self.sheets_service = GoogleSheetsService()
        self.zoom_service = ZoomAutomationService()
        self.is_running = False
        self.is_paused = False
        self.current_item = None
        self.processed_items = []
        self.failed_items = []
        self.status_callback: Optional[Callable] = None
        self.progress_callback: Optional[Callable] = None

    def set_status_callback(self, callback: Callable):
        """Define callback para atualização de status"""
        self.status_callback = callback

    def set_progress_callback(self, callback: Callable):
        """Define callback para atualização de progresso"""
        self.progress_callback = callback

    async def initialize(self):
        """Inicializa os serviços necessários"""
        try:
            app_logger.info("Inicializando processador de fila")

            # Valida configurações
            Settings.validate_required_settings()

            # Conecta ao Google Sheets (agora só autentica quando necessário)
            self.sheets_service.connect_to_spreadsheet(Settings.GOOGLE_SHEETS_URL)

            # Valida estrutura da planilha
            if not self.sheets_service.validate_spreadsheet_structure():
                raise Exception("Estrutura da planilha inválida")

            # Inicializa Zoom automation
            await self.zoom_service.initialize()

            # Faz login no Zoom
            login_success = await self.zoom_service.login(Settings.ZOOM_EMAIL, Settings.ZOOM_PASSWORD)
            if not login_success:
                raise Exception("Falha no login do Zoom")

            app_logger.info("Processador de fila inicializado com sucesso")

        except Exception as e:
            app_logger.error(f"Erro ao inicializar processador: {e}")
            raise

    async def start_processing(self):
        """Inicia o processamento da fila"""
        try:
            if self.is_running:
                app_logger.warning("Processador já está em execução")
                return

            self.is_running = True
            self.is_paused = False
            app_logger.info("Iniciando processamento da fila")

            if self.status_callback:
                self.status_callback("Processando...")

            # Busca itens pendentes
            pending_items = self.sheets_service.get_pending_items()

            if not pending_items:
                app_logger.info("Nenhum item pendente encontrado")
                if self.status_callback:
                    self.status_callback("Nenhum item pendente")
                return

            app_logger.info(f"Encontrados {len(pending_items)} itens para processar")

            total_items = len(pending_items)
            processed_count = 0

            # Processa cada item
            for item in pending_items:
                if not self.is_running:
                    app_logger.info("Processamento interrompido pelo usuário")
                    break

                # Verifica se está pausado
                while self.is_paused and self.is_running:
                    await asyncio.sleep(1)

                if not self.is_running:
                    break

                # Processa item atual
                self.current_item = item
                success = await self._process_single_item(item)

                if success:
                    self.processed_items.append(item)
                    processed_count += 1
                else:
                    self.failed_items.append(item)

                # Atualiza progresso
                if self.progress_callback:
                    progress = (processed_count / total_items) * 100
                    self.progress_callback(progress, processed_count, total_items)

                # Delay entre processamentos
                if self.is_running and processed_count < total_items:
                    app_logger.info(f"Aguardando {Settings.PROCESSING_DELAY}s antes do próximo item")
                    await asyncio.sleep(Settings.PROCESSING_DELAY)

            # Finaliza processamento
            self._finalize_processing(processed_count, len(self.failed_items))

        except Exception as e:
            app_logger.error(f"Erro durante processamento: {e}")
            if self.status_callback:
                self.status_callback(f"Erro: {str(e)}")
        finally:
            self.is_running = False
            self.current_item = None

    async def _process_single_item(self, item: Dict) -> bool:
        """
        Processa um único item da fila

        Args:
            item: Dicionário com dados do item

        Returns:
            True se processado com sucesso, False caso contrário
        """
        try:
            app_logger.info(f"Processando item: {item['nome_aula']}")

            if self.status_callback:
                self.status_callback(f"Processando: {item['nome_aula']}")

            # Atualiza status para "Processando"
            self.sheets_service.update_item_status(item['row_index'], Settings.STATUS_PROCESSANDO)

            # Valida data/hora da reunião
            meeting_datetime = parse_date_time(item['data'], item['horario'])
            if not meeting_datetime:
                app_logger.error(f"Data/hora inválida para item {item['nome_aula']}: {item['data']} {item['horario']}")
                self.sheets_service.update_item_status(item['row_index'], Settings.STATUS_ERRO)
                return False

            # Verifica se a reunião é no futuro
            if not is_future_datetime(meeting_datetime):
                app_logger.warning(f"Reunião no passado para item {item['nome_aula']}: {meeting_datetime}")
                # Continua processamento mesmo assim (pode ser intencional)

            # Processa com retry
            def create_meeting():
                return asyncio.run(self.zoom_service.create_meeting(item))

            meeting_url = retry_with_backoff(
                create_meeting,
                max_retries=Settings.MAX_RETRIES,
                backoff_factor=2.0
            )

            if meeting_url:
                # Sucesso - atualiza planilha com link
                self.sheets_service.update_item_status(
                    item['row_index'],
                    Settings.STATUS_CONCLUIDO,
                    meeting_url
                )
                app_logger.info(f"Item processado com sucesso: {item['nome_aula']} - {meeting_url}")
                return True
            else:
                # Falha - atualiza status para erro
                self.sheets_service.update_item_status(item['row_index'], Settings.STATUS_ERRO)
                app_logger.error(f"Falha ao processar item: {item['nome_aula']}")
                return False

        except Exception as e:
            app_logger.error(f"Erro ao processar item {item['nome_aula']}: {e}")
            try:
                self.sheets_service.update_item_status(item['row_index'], Settings.STATUS_ERRO)
            except:
                pass
            return False

    def pause_processing(self):
        """Pausa o processamento"""
        if self.is_running:
            self.is_paused = True
            app_logger.info("Processamento pausado")
            if self.status_callback:
                self.status_callback("Pausado")

    def resume_processing(self):
        """Resume o processamento"""
        if self.is_running and self.is_paused:
            self.is_paused = False
            app_logger.info("Processamento resumido")
            if self.status_callback:
                self.status_callback("Processando...")

    def stop_processing(self):
        """Para o processamento"""
        self.is_running = False
        self.is_paused = False
        app_logger.info("Processamento interrompido")
        if self.status_callback:
            self.status_callback("Parado")

    def _finalize_processing(self, success_count: int, failed_count: int):
        """Finaliza o processamento e reporta estatísticas"""
        total_processed = success_count + failed_count

        app_logger.info(f"Processamento concluído:")
        app_logger.info(f"  Total processado: {total_processed}")
        app_logger.info(f"  Sucessos: {success_count}")
        app_logger.info(f"  Falhas: {failed_count}")

        if self.status_callback:
            if failed_count == 0:
                self.status_callback(f"Concluído: {success_count} itens processados")
            else:
                self.status_callback(f"Concluído: {success_count} sucessos, {failed_count} falhas")

    async def process_specific_items(self, row_indices: List[int]):
        """
        Processa itens específicos por índice da linha

        Args:
            row_indices: Lista com índices das linhas para processar
        """
        try:
            if self.is_running:
                app_logger.warning("Processador já está em execução")
                return

            self.is_running = True
            app_logger.info(f"Processando itens específicos: {row_indices}")

            if self.status_callback:
                self.status_callback("Processando itens selecionados...")

            success_count = 0
            failed_count = 0

            for i, row_index in enumerate(row_indices):
                if not self.is_running:
                    break

                # Busca item na planilha
                item = self.sheets_service.get_item_by_row(row_index)
                if not item:
                    app_logger.warning(f"Item não encontrado na linha {row_index}")
                    continue

                # Processa item
                self.current_item = item
                success = await self._process_single_item(item)

                if success:
                    success_count += 1
                else:
                    failed_count += 1

                # Atualiza progresso
                if self.progress_callback:
                    progress = ((i + 1) / len(row_indices)) * 100
                    self.progress_callback(progress, i + 1, len(row_indices))

                # Delay entre processamentos
                if i < len(row_indices) - 1:
                    await asyncio.sleep(Settings.PROCESSING_DELAY)

            self._finalize_processing(success_count, failed_count)

        except Exception as e:
            app_logger.error(f"Erro ao processar itens específicos: {e}")
            if self.status_callback:
                self.status_callback(f"Erro: {str(e)}")
        finally:
            self.is_running = False
            self.current_item = None

    def get_status(self) -> Dict:
        """
        Retorna status atual do processador

        Returns:
            Dicionário com informações de status
        """
        return {
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'current_item': self.current_item['nome_aula'] if self.current_item else None,
            'processed_count': len(self.processed_items),
            'failed_count': len(self.failed_items),
            'total_processed': len(self.processed_items) + len(self.failed_items)
        }

    async def test_connection(self) -> Dict[str, bool]:
        """
        Testa conexões com serviços

        Returns:
            Dicionário com status das conexões
        """
        try:
            # Testa Google Sheets
            sheets_ok = False
            try:
                self.sheets_service.connect_to_spreadsheet(Settings.GOOGLE_SHEETS_URL)
                sheets_ok = self.sheets_service.validate_spreadsheet_structure()
            except:
                pass

            # Testa Zoom
            zoom_status = await self.zoom_service.check_zoom_status()

            return {
                'google_sheets': sheets_ok,
                'zoom_accessible': zoom_status.get('zoom_accessible', False),
                'zoom_logged_in': zoom_status.get('logged_in', False),
                'browser_ready': zoom_status.get('browser_ready', False)
            }

        except Exception as e:
            app_logger.error(f"Erro ao testar conexões: {e}")
            return {
                'google_sheets': False,
                'zoom_accessible': False,
                'zoom_logged_in': False,
                'browser_ready': False
            }

    async def cleanup(self):
        """Limpa recursos"""
        try:
            self.stop_processing()
            await self.zoom_service.close()
            app_logger.info("Cleanup realizado com sucesso")
        except Exception as e:
            app_logger.error(f"Erro durante cleanup: {e}")


def run_processor_async(processor, method_name, *args, **kwargs):
    """
    Executa método assíncrono do processador em thread separada

    Args:
        processor: Instância do QueueProcessor
        method_name: Nome do método para executar
        *args: Argumentos posicionais
        **kwargs: Argumentos nomeados
    """
    def run_in_thread():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            method = getattr(processor, method_name)
            loop.run_until_complete(method(*args, **kwargs))
        finally:
            loop.close()

    thread = threading.Thread(target=run_in_thread, daemon=True)
    thread.start()
    return thread