import os
import mysql.connector
from mysql.connector import errorcode
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

def testar_xampp():
    """Testa diferentes configurações para XAMPP"""
    
    configs_para_testar = [
        # Configuração padrão XAMPP
        {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '',
            'database': 'eletrica_bahiana',
            'charset': 'utf8mb4',
            'auth_plugin': 'mysql_native_password'
        },
        # Configuração com 127.0.0.1
        {
            'host': '127.0.0.1',
            'port': 3306,
            'user': 'root',
            'password': '',
            'database': 'eletrica_bahiana',
            'charset': 'utf8mb4',
            'auth_plugin': 'mysql_native_password'
        },
        # Configuração sem database específico
        {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '',
            'charset': 'utf8mb4',
            'auth_plugin': 'mysql_native_password'
        },
        # Configuração com socket (se aplicável)
        {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '',
            'database': 'eletrica_bahiana',
            'charset': 'utf8mb4',
            'use_unicode': True,
            'autocommit': False
        }
    ]
    
    print("=== Teste de Conexão XAMPP ===\n")
    
    for i, config in enumerate(configs_para_testar, 1):
        print(f"Teste {i}: {config}")
        try:
            cnx = mysql.connector.connect(**config)
            cursor = cnx.cursor()
            
            # Teste básico
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"  ✓ Conexão bem-sucedida! MySQL Version: {version[0]}")
            
            # Listar databases se não especificamos um
            if 'database' not in config:
                cursor.execute("SHOW DATABASES")
                databases = cursor.fetchall()
                print(f"  ✓ Databases disponíveis: {[db[0] for db in databases]}")
            else:
                # Verificar se a tabela existe
                cursor.execute("SHOW TABLES LIKE 'controle'")
                tabela = cursor.fetchone()
                if tabela:
                    print(f"  ✓ Tabela 'controle' encontrada!")
                    
                    # Verificar estrutura da tabela
                    cursor.execute("DESCRIBE controle")
                    colunas = cursor.fetchall()
                    print(f"  ✓ Colunas da tabela: {len(colunas)} colunas")
                    for col in colunas:
                        print(f"    - {col[0]} ({col[1]})")
                else:
                    print(f"  ⚠ Tabela 'controle' não encontrada!")
            
            cursor.close()
            cnx.close()
            print("  ✓ Conexão fechada com sucesso\n")
            return config  # Retorna a configuração que funcionou
            
        except mysql.connector.Error as err:
            print(f"  ✗ Erro MySQL:")
            if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
                print(f"    - Acesso negado: usuário ou senha incorretos")
            elif err.errno == errorcode.ER_BAD_DB_ERROR:
                print(f"    - Banco de dados não existe")
            elif err.errno == errorcode.CR_CONN_HOST_ERROR:
                print(f"    - Não foi possível conectar ao host")
            else:
                print(f"    - Erro [{err.errno}]: {err}")
            print()
            
        except Exception as e:
            print(f"  ✗ Erro inesperado: {e}\n")
    
    print("❌ Nenhuma configuração funcionou!")
    return None

def verificar_xampp_status():
    """Verifica se os serviços do XAMPP estão rodando"""
    print("=== Verificação do Status XAMPP ===")
    
    # Tentar conectar sem especificar database
    try:
        cnx = mysql.connector.connect(
            host='localhost',
            port=3306,
            user='root',
            password=''
        )
        cursor = cnx.cursor()
        
        # Verificar se MySQL está rodando
        cursor.execute("SHOW PROCESSLIST")
        processos = cursor.fetchall()
        print(f"✓ MySQL está rodando com {len(processos)} conexões ativas")
        
        # Verificar databases
        cursor.execute("SHOW DATABASES")
        databases = cursor.fetchall()
        db_names = [db[0] for db in databases]
        print(f"✓ Databases disponíveis: {db_names}")
        
        # Verificar se nosso database existe
        if 'eletrica_bahiana' in db_names:
            print("✓ Database 'eletrica_bahiana' existe")
        else:
            print("⚠ Database 'eletrica_bahiana' NÃO existe!")
            print("  Você precisa criar o database primeiro:")
            print("  CREATE DATABASE eletrica_bahiana;")
        
        cursor.close()
        cnx.close()
        
    except Exception as e:
        print(f"✗ Erro ao verificar XAMPP: {e}")
        print("\nSugestões:")
        print("1. Abra o XAMPP Control Panel")
        print("2. Certifique-se que MySQL está com status 'Running'")
        print("3. Se não estiver, clique em 'Start' no MySQL")

def testar_pymysql():
    """Testa conexão com PyMySQL como alternativa"""
    print("=== Teste com PyMySQL ===")
    
    try:
        import pymysql
        
        # Teste básico de conexão
        cnx = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password='',
            charset='utf8mb4'
        )
        cursor = cnx.cursor()
        
        # Verificar versão
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✓ PyMySQL conectou com sucesso! MySQL Version: {version[0]}")
        
        # Verificar databases
        cursor.execute("SHOW DATABASES")
        databases = cursor.fetchall()
        db_names = [db[0] for db in databases]
        print(f"✓ Databases disponíveis: {db_names}")
        
        # Testar com database específico
        if 'eletrica_bahiana' in db_names:
            cursor.execute("USE eletrica_bahiana")
            cursor.execute("SHOW TABLES LIKE 'controle'")
            tabela = cursor.fetchone()
            if tabela:
                print("✓ Tabela 'controle' encontrada via PyMySQL!")
            else:
                print("⚠ Tabela 'controle' não encontrada")
        
        cursor.close()
        cnx.close()
        print("✓ PyMySQL funcionando perfeitamente!")
        return True
        
    except ImportError:
        print("⚠ PyMySQL não está instalado")
        print("  Para instalar: pip install PyMySQL")
        return False
    except Exception as e:
        print(f"✗ Erro com PyMySQL: {e}")
        return False

def main():
    print("Verificando status do XAMPP...")
    verificar_xampp_status()
    print("\n" + "="*50 + "\n")
    
    print("Testando configurações de conexão...")
    config_funcionou = testar_xampp()
    
    print("\n" + "="*50 + "\n")
    
    print("Testando PyMySQL como alternativa...")
    pymysql_ok = testar_pymysql()
    
    print("\n" + "="*50 + "\n")
    
    if config_funcionou:
        print("🎉 Configuração mysql-connector-python que funcionou:")
        for key, value in config_funcionou.items():
            print(f"  {key}: {value}")
        print("\nUse esta configuração no seu .env!")
    elif pymysql_ok:
        print("🎉 PyMySQL está funcionando!")
        print("Recomendação: Use o script main_pymysql.py")
        print("Comandos:")
        print("  pip uninstall mysql-connector-python -y")
        print("  pip install PyMySQL")
        print("  python main_pymysql.py")
    else:
        print("\n🔧 Soluções sugeridas:")
        print("1. Verifique se o XAMPP Control Panel mostra MySQL como 'Running'")
        print("2. Tente reiniciar o MySQL no XAMPP")
        print("3. Verifique se não há outro MySQL rodando na porta 3306")
        print("4. Tente acessar via phpMyAdmin para confirmar que está funcionando")
        print("5. Instale PyMySQL: pip install PyMySQL")

if __name__ == '__main__':
    main()