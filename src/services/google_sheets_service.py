import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from typing import List, Dict, Optional
import pandas as pd
import os

from src.config.settings import Settings
from src.utils.logger import app_logger


class GoogleSheetsService:
    def __init__(self):
        self.client = None
        self.spreadsheet = None
        self.worksheet = None
        self.authenticated = False

    def _authenticate(self):
        """Autentica com Google Sheets API"""
        try:
            # Verifica se arquivo de credenciais existe
            if not os.path.exists(Settings.GOOGLE_SHEETS_CREDENTIALS_PATH):
                raise FileNotFoundError(f"Arquivo de credenciais não encontrado: {Settings.GOOGLE_SHEETS_CREDENTIALS_PATH}")

            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]

            credentials = ServiceAccountCredentials.from_json_keyfile_name(
                Settings.GOOGLE_SHEETS_CREDENTIALS_PATH,
                scope
            )

            self.client = gspread.authorize(credentials)
            self.authenticated = True
            app_logger.info("Autenticação com Google Sheets realizada com sucesso")

        except Exception as e:
            app_logger.error(f"Erro na autenticação Google Sheets: {e}")
            self.authenticated = False
            raise

    def connect_to_spreadsheet(self, spreadsheet_url: str):
        """
        Conecta à planilha do Google Sheets

        Args:
            spreadsheet_url: URL da planilha
        """
        try:
            # Autentica se ainda não foi feito
            if not self.authenticated:
                self._authenticate()

            self.spreadsheet = self.client.open_by_url(spreadsheet_url)
            self.worksheet = self.spreadsheet.sheet1  # Primeira aba
            app_logger.info(f"Conectado à planilha: {self.spreadsheet.title}")

        except Exception as e:
            app_logger.error(f"Erro ao conectar à planilha: {e}")
            raise

    def get_pending_items(self) -> List[Dict]:
        """
        Busca itens com status 'Aguardando' na planilha

        Returns:
            Lista de dicionários com dados dos itens
        """
        try:
            # Obtém todos os valores da planilha
            all_values = self.worksheet.get_all_values()

            if not all_values:
                app_logger.warning("Planilha está vazia")
                return []

            # Primeira linha é cabeçalho
            headers = all_values[0] if all_values else []
            data_rows = all_values[1:] if len(all_values) > 1 else []

            pending_items = []

            for row_index, row in enumerate(data_rows, start=2):  # +2 porque começamos da linha 2
                # Garante que a linha tenha o número mínimo de colunas
                while len(row) < len(Settings.COLUMNS):
                    row.append('')

                status = row[Settings.COLUMNS['STATUS']] if len(row) > Settings.COLUMNS['STATUS'] else ''

                if status == Settings.STATUS_AGUARDANDO:
                    item = {
                        'row_index': row_index,
                        'nome_aula': row[Settings.COLUMNS['NOME_AULA']],
                        'data': row[Settings.COLUMNS['DATA']],
                        'horario': row[Settings.COLUMNS['HORARIO']],
                        'duracao': row[Settings.COLUMNS['DURACAO']],
                        'status': status,
                        'link_reuniao': row[Settings.COLUMNS['LINK_REUNIAO']] if len(row) > Settings.COLUMNS['LINK_REUNIAO'] else '',
                        'data_processamento': row[Settings.COLUMNS['DATA_PROCESSAMENTO']] if len(row) > Settings.COLUMNS['DATA_PROCESSAMENTO'] else ''
                    }
                    pending_items.append(item)

            app_logger.info(f"Encontrados {len(pending_items)} itens pendentes")
            return pending_items

        except Exception as e:
            app_logger.error(f"Erro ao buscar itens pendentes: {e}")
            raise

    def update_item_status(self, row_index: int, status: str, meeting_link: str = None):
        """
        Atualiza status do item na planilha

        Args:
            row_index: Índice da linha na planilha
            status: Novo status
            meeting_link: Link da reunião (opcional)
        """
        try:
            # Atualiza status
            status_cell = f'{chr(65 + Settings.COLUMNS["STATUS"])}{row_index}'
            self.worksheet.update(status_cell, status)

            # Atualiza data de processamento
            processing_date_cell = f'{chr(65 + Settings.COLUMNS["DATA_PROCESSAMENTO"])}{row_index}'
            current_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            self.worksheet.update(processing_date_cell, current_time)

            # Atualiza link da reunião se fornecido
            if meeting_link:
                link_cell = f'{chr(65 + Settings.COLUMNS["LINK_REUNIAO"])}{row_index}'
                self.worksheet.update(link_cell, meeting_link)

            app_logger.info(f"Status atualizado para linha {row_index}: {status}")

        except Exception as e:
            app_logger.error(f"Erro ao atualizar status da linha {row_index}: {e}")
            raise

    def get_item_by_row(self, row_index: int) -> Optional[Dict]:
        """
        Busca item específico por índice da linha

        Args:
            row_index: Índice da linha

        Returns:
            Dicionário com dados do item ou None
        """
        try:
            row_values = self.worksheet.row_values(row_index)

            if not row_values:
                return None

            # Garante que a linha tenha o número mínimo de colunas
            while len(row_values) < len(Settings.COLUMNS):
                row_values.append('')

            item = {
                'row_index': row_index,
                'nome_aula': row_values[Settings.COLUMNS['NOME_AULA']],
                'data': row_values[Settings.COLUMNS['DATA']],
                'horario': row_values[Settings.COLUMNS['HORARIO']],
                'duracao': row_values[Settings.COLUMNS['DURACAO']],
                'status': row_values[Settings.COLUMNS['STATUS']],
                'link_reuniao': row_values[Settings.COLUMNS['LINK_REUNIAO']] if len(row_values) > Settings.COLUMNS['LINK_REUNIAO'] else '',
                'data_processamento': row_values[Settings.COLUMNS['DATA_PROCESSAMENTO']] if len(row_values) > Settings.COLUMNS['DATA_PROCESSAMENTO'] else ''
            }

            return item

        except Exception as e:
            app_logger.error(f"Erro ao buscar item da linha {row_index}: {e}")
            return None

    def get_all_items(self) -> List[Dict]:
        """
        Busca todos os itens da planilha

        Returns:
            Lista de dicionários com todos os itens
        """
        try:
            all_values = self.worksheet.get_all_values()

            if not all_values or len(all_values) < 2:
                return []

            data_rows = all_values[1:]  # Pula cabeçalho
            items = []

            for row_index, row in enumerate(data_rows, start=2):
                # Garante que a linha tenha o número mínimo de colunas
                while len(row) < len(Settings.COLUMNS):
                    row.append('')

                item = {
                    'row_index': row_index,
                    'nome_aula': row[Settings.COLUMNS['NOME_AULA']],
                    'data': row[Settings.COLUMNS['DATA']],
                    'horario': row[Settings.COLUMNS['HORARIO']],
                    'duracao': row[Settings.COLUMNS['DURACAO']],
                    'status': row[Settings.COLUMNS['STATUS']],
                    'link_reuniao': row[Settings.COLUMNS['LINK_REUNIAO']] if len(row) > Settings.COLUMNS['LINK_REUNIAO'] else '',
                    'data_processamento': row[Settings.COLUMNS['DATA_PROCESSAMENTO']] if len(row) > Settings.COLUMNS['DATA_PROCESSAMENTO'] else ''
                }
                items.append(item)

            return items

        except Exception as e:
            app_logger.error(f"Erro ao buscar todos os itens: {e}")
            raise

    def validate_spreadsheet_structure(self) -> bool:
        """
        Valida se a planilha tem a estrutura esperada

        Returns:
            True se válida, False caso contrário
        """
        try:
            if not self.worksheet:
                return False

            # Verifica se há pelo menos o cabeçalho
            first_row = self.worksheet.row_values(1)

            if len(first_row) < len(Settings.COLUMNS):
                app_logger.warning(f"Planilha não tem colunas suficientes. Esperado: {len(Settings.COLUMNS)}, Encontrado: {len(first_row)}")
                return False

            expected_headers = [
                'Nome da Aula', 'Data', 'Horário', 'Duração',
                'Status', 'Link da Reunião', 'Data de Processamento'
            ]

            app_logger.info("Estrutura da planilha validada com sucesso")
            return True

        except Exception as e:
            app_logger.error(f"Erro ao validar estrutura da planilha: {e}")
            return False