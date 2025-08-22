import subprocess
import sys
import os

def verificar_e_corrigir_mysql_connector():
    """Verifica e corrige problemas com mysql-connector-python"""
    
    print("=== Diagnóstico e Correção MySQL Connector ===\n")
    
    # 1. Verificar versão atual
    try:
        import mysql.connector
        print(f"✓ mysql-connector-python está instalado")
        print(f"  Versão: {mysql.connector.__version__}")
    except ImportError:
        print("✗ mysql-connector-python não está instalado")
        return False
    
    # 2. Verificar versão do Python
    python_version = sys.version
    print(f"✓ Python Version: {python_version}")
    
    # 3. Verificar se há conflitos
    try:
        import MySQLdb
        print("⚠ Detectado MySQLdb (pode causar conflito)")
    except ImportError:
        print("✓ Sem conflito MySQLdb")
    
    # 4. Tentar diferentes abordagens de conexão
    print("\n=== Testando Diferentes Abordagens ===")
    
    # Abordagem 1: Connector básico
    print("\n1. Teste com mysql-connector-python básico:")
    try:
        import mysql.connector
        cnx = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            port=3306
        )
        print("  ✓ Conexão básica funcionou!")
        cnx.close()
        return True
    except Exception as e:
        print(f"  ✗ Erro: {e}")
    
    # Abordagem 2: Usando pymysql
    print("\n2. Teste com PyMySQL:")
    try:
        import pymysql
        cnx = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            port=3306,
            charset='utf8mb4'
        )
        print("  ✓ PyMySQL funcionou!")
        cnx.close()
        return "pymysql"
    except ImportError:
        print("  ⚠ PyMySQL não está instalado")
    except Exception as e:
        print(f"  ✗ Erro PyMySQL: {e}")
    
    return False

def instalar_alternativa():
    """Instala uma alternativa ao mysql-connector-python"""
    print("\n=== Instalando Alternativas ===")
    
    # Desinstalar connector problemático
    print("1. Desinstalando mysql-connector-python...")
    subprocess.run([sys.executable, "-m", "pip", "uninstall", "mysql-connector-python", "-y"])
    
    # Instalar PyMySQL
    print("2. Instalando PyMySQL...")
    subprocess.run([sys.executable, "-m", "pip", "install", "PyMySQL"])
    
    print("✓ Alternativa instalada!")

def verificar_xampp():
    """Verifica problemas específicos do XAMPP"""
    print("\n=== Verificação Específica XAMPP ===")
    
    try:
        # Tentar conectar com configurações específicas do XAMPP
        import mysql.connector
        configs_xampp = [
            {
                'host': 'localhost',
                'user': 'root',
                'password': '',
                'port': 3306,
                'auth_plugin': 'mysql_native_password'
            },
            {
                'host': '127.0.0.1',
                'user': 'root',
                'password': '',
                'port': 3306,
                'charset': 'utf8mb4'
            }
        ]
        
        for i, config in enumerate(configs_xampp, 1):
            print(f"\nTeste XAMPP {i}: {config}")
            try:
                cnx = mysql.connector.connect(**config)
                cursor = cnx.cursor()
                cursor.execute("SELECT VERSION()")
                version = cursor.fetchone()
                print(f"  ✓ Sucesso! MySQL {version[0]}")
                cursor.close()
                cnx.close()
                return config
            except Exception as e:
                print(f"  ✗ Falhou: {e}")
        
    except ImportError:
        print("mysql-connector-python não disponível")
    
    return None

def diagnostico_completo():
    """Executa diagnóstico completo do sistema"""
    print("=== Diagnóstico Completo do Sistema ===\n")
    
    # 1. Verificar Python
    print(f"1. Python: {sys.version}")
    
    # 2. Verificar pip
    try:
        import pip
        print(f"2. pip: Disponível")
    except ImportError:
        print("2. pip: Não disponível")
    
    # 3. Verificar pandas
    try:
        import pandas as pd
        print(f"3. pandas: {pd.__version__}")
    except ImportError:
        print("3. pandas: Não instalado")
    
    # 4. Verificar openpyxl
    try:
        import openpyxl
        print(f"4. openpyxl: {openpyxl.__version__}")
    except ImportError:
        print("4. openpyxl: Não instalado")
    
    # 5. Verificar mysql-connector-python
    try:
        import mysql.connector
        print(f"5. mysql-connector-python: {mysql.connector.__version__}")
    except ImportError:
        print("5. mysql-connector-python: Não instalado")
    
    # 6. Verificar PyMySQL
    try:
        import pymysql
        print(f"6. PyMySQL: {pymysql.__version__}")
    except ImportError:
        print("6. PyMySQL: Não instalado")
    
    # 7. Verificar dotenv
    try:
        import dotenv
        print(f"7. python-dotenv: Disponível")
    except ImportError:
        print("7. python-dotenv: Não instalado")
    
    print()

def solucoes_recomendadas():
    """Lista soluções recomendadas baseadas no diagnóstico"""
    print("=== Soluções Recomendadas ===\n")
    
    print("1. **Solução PyMySQL (Recomendada para XAMPP)**:")
    print("   pip uninstall mysql-connector-python -y")
    print("   pip install PyMySQL")
    print("   python main_pymysql.py")
    print()
    
    print("2. **Reinstalar mysql-connector-python**:")
    print("   pip uninstall mysql-connector-python -y")
    print("   pip install mysql-connector-python==8.0.33")
    print("   python main.py")
    print()
    
    print("3. **Verificar XAMPP**:")
    print("   - Abrir XAMPP Control Panel")
    print("   - Verificar se MySQL está 'Running'")
    print("   - Testar http://localhost/phpmyadmin")
    print()
    
    print("4. **Instalar todas as dependências**:")
    print("   pip install -r requirements.txt")
    print()

def main():
    print("🔍 Diagnóstico de Problemas MySQL Connector\n")
    
    # Executar diagnóstico completo
    diagnostico_completo()
    
    # Verificar e corrigir mysql-connector
    resultado = verificar_e_corrigir_mysql_connector()
    
    # Verificar configurações específicas do XAMPP
    xampp_config = verificar_xampp()
    
    print("\n" + "="*60 + "\n")
    
    if resultado == True:
        print("✅ mysql-connector-python está funcionando!")
        if xampp_config:
            print("✅ Configuração XAMPP encontrada!")
            print("Você pode usar o script main.py")
    elif resultado == "pymysql":
        print("✅ PyMySQL está funcionando como alternativa!")
        print("Recomendação: Use main_pymysql.py")
    else:
        print("❌ Problemas detectados.")
        resposta = input("\nDeseja tentar instalar PyMySQL como alternativa? (s/n): ")
        if resposta.lower() in ['s', 'sim', 'y', 'yes']:
            instalar_alternativa()
            print("\n✅ Tente agora: python main_pymysql.py")
        else:
            solucoes_recomendadas()

if __name__ == '__main__':
    main()