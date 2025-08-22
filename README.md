# 📊 Importador Excel para MySQL

Sistema para importação automática de dados do Excel para banco de dados MySQL, desenvolvido especificamente para controle de operações da Elétrica Bahiana.

## 🚀 Funcionalidades

- ✅ **Importação automática** de planilhas Excel (.xlsx) para MySQL
- ✅ **Normalização de colunas** com aliases inteligentes
- ✅ **Conversão de tipos** automática (datas, decimais, enums)
- ✅ **Suporte a formatos brasileiros** (DD/MM/YYYY, vírgula decimal)
- ✅ **Inserção em lotes** para melhor performance
- ✅ **Validação de dados** e tratamento de erros
- ✅ **Compatibilidade com XAMPP** e MySQL standalone
- ✅ **Diagnóstico automático** de problemas de conexão

## 📋 Pré-requisitos

### Software necessário:
- **Python 3.7+**
- **MySQL** (via XAMPP ou instalação standalone)
- **Planilha Excel** com os dados para importação

### Estrutura esperada da planilha:
O sistema reconhece automaticamente colunas com os seguintes nomes (ou variações):

| Coluna | Aliases aceitos |
|--------|----------------|
| DATA | data, data operação, dt |
| CÓDIGO | codigo, cód, cod |
| DESCRIÇÃO | descricao, desc |
| CLIENTE | cliente, nome cliente |
| METRO | metro, metros, qtd m, qtd(m) |
| EXPEDIÇÃO | expedição, resp.expedicao |
| CORTE? | corte?, corte, foi cortado? |
| SAIU? | saiu?, saiu, saiu ponta? |
| SEPARADOR | separador, separador responsável |
| PONTA | ponta, ponta? |
| NF | nf, nota, nota fiscal |
| VALOR PONTA | valor ponta, vlr ponta |
| OBS | obs, observação, observações |

## 🛠️ Instalação

### 1. Clone ou baixe o projeto
```bash
git clone <url-do-repositorio>
cd importacao-excel-mysql
```

### 2. Crie um ambiente virtual
```bash
python -m venv venv
```

### 3. Ative o ambiente virtual
**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Instale as dependências
```bash
pip install -r requirements.txt
```

### 5. Configure o banco de dados
Crie o banco de dados e a tabela:

```sql
CREATE DATABASE seu_banco_de_dados;
USE seu_banco_de_dados;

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
```

## ⚙️ Configuração

### 1. Crie o arquivo `.env`
Copie o arquivo `.env.example` para `.env` e configure:

```bash
# Configurações do Banco de Dados
DB_HOST=seuHost
DB_PORT=suaPorta
DB_USER=seuUsuario
DB_PASSWORD=suaSenha
DB_NAME=seuBancoDeDados

# Caminho do arquivo Excel (use barras duplas no Windows)
EXCEL_PATH=C:\\caminho\\para\\seu\\arquivo.xlsx

# Nome da aba (deixe vazio para usar a primeira aba)
SHEET_NAME=

# Tamanho do lote para inserção
BATCH_SIZE=1000

# Formato de data (true para DD/MM/YYYY, false para MM/DD/YYYY)
DATE_DAYFIRST=true
```

### 2. Ajuste o caminho do Excel
- **Windows:** Use barras duplas `C:\\Users\\usuario\\arquivo.xlsx`
- **Linux/Mac:** Use barras simples `/home/usuario/arquivo.xlsx`

## 🚀 Como usar

### Método 1: Execução direta
```bash
python main.py
```

### Método 2: Com PyMySQL (recomendado para XAMPP)
Se houver problemas de conectividade:

```bash
# 1. Diagnosticar problemas
python fix_mysql_connector.py

# 2. Instalar PyMySQL se necessário
pip uninstall mysql-connector-python -y
pip install PyMySQL

# 3. Executar com PyMySQL
python main_pymysql.py
```

### Método 3: Diagnóstico do XAMPP
Para testar a conexão com XAMPP:
```bash
python test_xampp.py
```

## 🔧 Solução de Problemas

### Erro "Failed raising error"
```bash
# Solução 1: Use PyMySQL
pip uninstall mysql-connector-python -y
pip install PyMySQL
python main_pymysql.py

# Solução 2: Reinstale o connector
pip uninstall mysql-connector-python -y
pip install mysql-connector-python==8.0.33
```

### Erro "Arquivo não encontrado"
- Verifique o caminho no `.env`
- Use barras duplas no Windows: `C:\\Users\\...`
- Certifique-se que o arquivo existe

### Erro "Banco de dados não existe"
```sql
CREATE DATABASE nome_do_seu_banco;
```

### Erro "Tabela não existe"
Execute o SQL de criação da tabela mostrado na instalação.

### XAMPP não conecta
1. Abra o XAMPP Control Panel
2. Certifique-se que MySQL está "Running"
3. Teste via phpMyAdmin: http://localhost/phpmyadmin

## 📁 Estrutura do Projeto

```
importacao-excel-mysql/
├── main.py                 # Script principal (mysql-connector)
├── main_pymysql.py         # Script principal (PyMySQL)
├── test_xampp.py           # Teste de conexão XAMPP
├── fix_mysql_connector.py  # Diagnóstico de problemas
├── .env                    # Configurações (não incluído no git)
├── .env.example           # Exemplo de configurações
├── .gitignore             # Arquivos ignorados pelo git
├── README.md              # Este arquivo
├── requirements.txt       # Dependências Python
└── venv/                  # Ambiente virtual (não incluído no git)
```

## 📦 Dependências

- `pandas` - Manipulação de dados Excel
- `openpyxl` - Leitura de arquivos .xlsx
- `mysql-connector-python` - Conector MySQL oficial
- `PyMySQL` - Conector MySQL alternativo
- `python-dotenv` - Carregamento de variáveis de ambiente

## 🤝 Contribuindo

1. Faça um Fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Notas Importantes

### Formatos de Data Suportados:
- `DD/MM/YYYY` (padrão brasileiro)
- `MM/DD/YYYY` (padrão americano)
- `YYYY-MM-DD` (ISO)
- Números seriais do Excel

### Formatos de Número Suportados:
- `1.234,56` (padrão brasileiro)
- `1,234.56` (padrão americano)
- Conversão automática para Decimal

### Valores Enum:
- **SIM:** sim, s, x, 1, true, verdadeiro, ok, yes, y
- **NÃO:** qualquer outro valor (padrão)

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique a seção "Solução de Problemas"
2. Execute os scripts de diagnóstico
3. Abra uma issue no repositório