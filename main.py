import os
import math
import re
from datetime import datetime, date
from decimal import Decimal, InvalidOperation

import pandas as pd
import mysql.connector
from mysql.connector import errorcode
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', '3306')),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', ''),
    'charset': 'utf8mb4',
    'use_unicode': True,
    'autocommit': False,
    'connect_timeout': 30,
    'auth_plugin': 'mysql_native_password',
    'raise_on_warnings': False
}

EXCEL_PATH = os.getenv('EXCEL_PATH', '').strip()
SHEET_NAME = os.getenv('SHEET_NAME', '').strip() or None
BATCH_SIZE = int(os.getenv('BATCH_SIZE', '1000'))
DATE_DAYFIRST = os.getenv('DATE_DAYFIRST', 'true').strip().lower() in {'1','true','t','yes','y','sim','s'}

if not EXCEL_PATH:
    raise RuntimeError('EXCEL_PATH não informado no .env')

def testar_conexao_mysql():
    """Testa a conexão com o banco de dados antes de processar o Excel"""
    print("Testando conexão com o banco de dados...")
    print(f"Host: {DB_CONFIG['host']}")
    print(f"Port: {DB_CONFIG['port']}")
    print(f"User: {DB_CONFIG['user']}")
    print(f"Database: {DB_CONFIG['database']}")
    
    try:
        cnx = mysql.connector.connect(**DB_CONFIG)
        cursor = cnx.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        cursor.close()
        cnx.close()
        print("✓ Conexão com o banco de dados estabelecida com sucesso!")
        return True
    except mysql.connector.Error as err:
        print(f"✗ Erro na conexão com o banco de dados:")
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("  - Usuário ou senha incorretos")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print("  - Banco de dados não existe")
        elif err.errno == errorcode.CR_CONN_HOST_ERROR:
            print("  - Não foi possível conectar ao servidor MySQL")
            print("  - Verifique se o MySQL está rodando")
            print("  - Verifique o host e porta")
        else:
            print(f"  - Erro: {err}")
        return False
    except Exception as e:
        print(f"✗ Erro inesperado: {e}")
        return False

def verificar_tabela_existe():
    """Verifica se a tabela 'controle' existe no banco de dados"""
    try:
        cnx = mysql.connector.connect(**DB_CONFIG)
        cursor = cnx.cursor()
        cursor.execute("""
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_schema = %s AND table_name = 'controle'
        """, (DB_CONFIG['database'],))
        result = cursor.fetchone()
        cursor.close()
        cnx.close()
        
        if result[0] > 0:
            print("✓ Tabela 'controle' encontrada")
            return True
        else:
            print("✗ Tabela 'controle' não existe")
            print("Você precisa criar a tabela primeiro. SQL sugerido:")
            print("""
CREATE TABLE controle (
    id INT AUTO_INCREMENT PRIMARY KEY,
    data_operacao DATE,
    codigo VARCHAR(50),
    descricao TEXT,
    cliente VARCHAR(255),
    qtd_metros DECIMAL(10,2),
    responsavel_expedicao VARCHAR(255),
    corte ENUM('SIM', 'NAO'),
    saiu ENUM('SIM', 'NAO'),
    separador_responsavel VARCHAR(255),
    ponta ENUM('SIM', 'NAO'),
    nf VARCHAR(50),
    vlr_ponta DECIMAL(10,2),
    observacoes TEXT
);
            """)
            return False
    except Exception as e:
        print(f"✗ Erro ao verificar tabela: {e}")
        return False

def to_enum_sim_nao(value):
    if value is None:
        return 'NAO'
    s = str(value).strip().lower()
    if s in {'sim','s','x','1','true','verdadeiro','ok','yes','y'}:
        return 'SIM'
    return 'NAO'

def to_date(value):
    """
    Converte valores do Excel para date.
    Suporta:
    - DD/MM/YYYY (Brasil)
    - MM/DD/YYYY (EUA)
    - YYYY-MM-DD
    - datetime/date do pandas ou Python
    - Números seriais do Excel
    """
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None

    # Já é date/datetime
    if isinstance(value, (datetime, pd.Timestamp)):
        return value.date()
    if isinstance(value, date):
        return value

    # Número serial do Excel
    if isinstance(value, (int, float)) and not math.isnan(value):
        try:
            ts = pd.to_datetime(value, unit="D", origin="1899-12-30", errors="coerce")
            if not pd.isna(ts):
                return ts.date()
        except Exception:
            pass

    # String
    s = str(value).strip()
    if not s:
        return None

    # Tentar detectar se é formato BR (dd/mm/yyyy) ou US (mm/dd/yyyy)
    if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", s):
        dia, mes, ano = map(int, s.split("/"))
        try:
            if dia > 12:  # certeza que é dd/mm/yyyy
                return datetime.strptime(s, "%d/%m/%Y").date()
            elif mes > 12:  # certeza que é mm/dd/yyyy
                return datetime.strptime(s, "%m/%d/%Y").date()
            else:
                # Ambíguo (ex.: 05/06/2024) → usa DATE_DAYFIRST do .env
                fmt = "%d/%m/%Y" if DATE_DAYFIRST else "%m/%d/%Y"
                return datetime.strptime(s, fmt).date()
        except Exception:
            pass

    # YYYY-MM-DD
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return datetime.strptime(s, "%Y-%m-%d").date()

    # Fallback genérico
    ts = pd.to_datetime(s, dayfirst=DATE_DAYFIRST, errors="coerce")
    if not pd.isna(ts):
        return ts.date()

    return None

def to_decimal(value):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    s = str(value).strip()
    if s == '':
        return None
    # Heurística: vírgula decimal com milhares
    if ',' in s and s.count(',') == 1 and s.count('.') > 1:
        s = s.replace('.', '').replace(',', '.')
    else:
        s = s.replace(',', '.')
    try:
        return Decimal(s)
    except InvalidOperation:
        return None

def to_str_or_none(value):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    s = str(value).strip()
    return s if s != '' else None

def normaliza_colunas(df):
    aliases = {
        'DATA': {'data','data operação','data-operacao','data_operacao','data operação','dt','data-operação'},
        'CÓDIGO': {'codigo','cód','cod','código','código item','cod_item'},
        'DESCRIÇÃO': {'descricao','descrição','desc'},
        'CLIENTE': {'cliente','nome cliente','nm cliente'},
        'METRO': {'metro','metros','qtd m','qtd(m)','qtd_metros','qtd metro','qtd(metros)'},
        'EXPEDIÇÃO': {'expedição','expedicao','resp.expedicao','responsável expedição','responsavel expedicao'},
        'CORTE?': {'corte?','corte','foi cortado?','foi_cortado'},
        'SAIU?': {'saiu?','saiu','saiu ponta?','saiu_ponta'},
        'SEPARADOR': {'separador','separador_responsavel','separador responsável','separador-responsavel'},
        'PONTA': {'ponta','ponta?'},
        'NF': {'nf','nota','nota fiscal','n.f.'},
        'VALOR PONTA': {'valor ponta','vlr ponta','vlr_ponta','valor_ponta'},
        'OBS': {'obs','observação','observacoes','observações','obs.'},
    }
    rev = {}
    for canon, group in aliases.items():
        rev[canon.lower()] = canon
        for a in group:
            rev[a.lower()] = canon
    new_cols = {}
    for c in df.columns:
        key = str(c).strip().lower()
        new_cols[c] = rev.get(key, c)
    df = df.rename(columns=new_cols)
    return df

def carregar_excel(path, sheet_name=None):
    print(f"Carregando Excel: {path}")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    
    # engine='openpyxl' é mais estável para .xlsx
    if sheet_name:
        df = pd.read_excel(path, sheet_name=sheet_name, engine="openpyxl")
        print(f"✓ Excel carregado da aba '{sheet_name}' com {len(df)} linhas")
    else:
        df = pd.read_excel(path, engine="openpyxl")
        print(f"✓ Excel carregado com {len(df)} linhas")
    
    return df

def preparar_registros(df):
    df = normaliza_colunas(df)
    required = ['DATA','CÓDIGO','DESCRIÇÃO','CLIENTE','METRO','EXPEDIÇÃO','CORTE?','SAIU?','SEPARADOR','PONTA','NF','VALOR PONTA','OBS']
    missing = [c for c in required if c not in df.columns]
    if missing:
        print(f"Colunas disponíveis: {list(df.columns)}")
        raise ValueError(f'Colunas ausentes no Excel: {missing}')
    
    print("Preparando registros...")
    registros = []
    erros = []
    
    for idx, row in df.iterrows():
        try:
            data_operacao = to_date(row['DATA'])
            codigo = to_str_or_none(row['CÓDIGO'])
            descricao = to_str_or_none(row['DESCRIÇÃO'])
            cliente = to_str_or_none(row['CLIENTE'])
            qtd_metros = to_decimal(row['METRO'])
            responsavel_expedicao = to_str_or_none(row['EXPEDIÇÃO'])
            corte = to_enum_sim_nao(row['CORTE?'])
            saiu = to_enum_sim_nao(row['SAIU?'])
            separador_responsavel = to_str_or_none(row['SEPARADOR'])
            ponta = to_enum_sim_nao(row['PONTA'])
            nf_raw = to_str_or_none(row['NF'])
            if nf_raw and nf_raw.endswith('.0'):
                nf_raw = nf_raw[:-2]
            vlr_ponta = to_decimal(row['VALOR PONTA'])
            observacoes = to_str_or_none(row['OBS'])
            
            registros.append((data_operacao,codigo,descricao,cliente,qtd_metros,responsavel_expedicao,corte,saiu,separador_responsavel,ponta,nf_raw,vlr_ponta,observacoes))
        except Exception as e:
            erros.append(f"Linha {idx + 2}: {e}")
    
    if erros:
        print("Erros encontrados ao processar registros:")
        for erro in erros[:10]:  # mostrar apenas os primeiros 10 erros
            print(f"  - {erro}")
        if len(erros) > 10:
            print(f"  ... e mais {len(erros) - 10} erros")
    
    print(f"✓ {len(registros)} registros preparados para inserção")
    return registros

def inserir_mysql(registros):
    if not registros:
        print("Nenhum registro para inserir")
        return
    
    insert_sql = (
        'INSERT INTO controle '
        '(data_operacao, codigo, descricao, cliente, qtd_metros, responsavel_expedicao, '
        'corte, saiu, separador_responsavel, ponta, nf, vlr_ponta, observacoes) '
        'VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'
    )
    
    cnx = None
    cur = None
    total = 0
    
    try:
        print("Conectando ao banco de dados...")
        cnx = mysql.connector.connect(**DB_CONFIG)
        cur = cnx.cursor()
        
        print(f"Iniciando inserção de {len(registros)} registros...")
        for i in range(0, len(registros), BATCH_SIZE):
            lote = registros[i:i+BATCH_SIZE]
            cur.executemany(insert_sql, lote)
            cnx.commit()
            total += len(lote)
            print(f'Inseridos {total}/{len(registros)} registros...')
        
        print(f'✓ Concluído! Total inserido: {total}')
        
    except mysql.connector.Error as err:
        if cnx:
            cnx.rollback()
        if err.errno == errorcode.ER_DUP_ENTRY:
            print('✗ Erro: Chave duplicada (ER_DUP_ENTRY). Verifique duplicidades no Excel.')
        elif err.errno == errorcode.ER_NO_SUCH_TABLE:
            print('✗ Erro: Tabela "controle" não existe. Crie a tabela primeiro.')
        else:
            print(f'✗ Erro MySQL [{err.errno}]: {err}')
        raise
    except Exception as e:
        if cnx:
            cnx.rollback()
        print(f'✗ Erro inesperado: {e}')
        raise
    finally:
        if cur:
            cur.close()
        if cnx:
            cnx.close()

def main():
    print("=== Importador Excel para MySQL ===")
    
    # 1. Testar conexão
    if not testar_conexao_mysql():
        print("\n❌ Falha na conexão. Verifique:")
        print("1. Se o MySQL está rodando")
        print("2. Se as credenciais no .env estão corretas")
        print("3. Se o banco 'eletrica_bahiana' existe")
        return
    
    # 2. Verificar se a tabela existe
    if not verificar_tabela_existe():
        return
    
    # 3. Carregar e processar Excel
    try:
        df = carregar_excel(EXCEL_PATH, SHEET_NAME)
        registros = preparar_registros(df)
        inserir_mysql(registros)
        print("\n✅ Importação concluída com sucesso!")
    except FileNotFoundError as e:
        print(f"❌ {e}")
    except Exception as e:
        print(f"❌ Erro durante a importação: {e}")

if __name__ == '__main__':
    main()