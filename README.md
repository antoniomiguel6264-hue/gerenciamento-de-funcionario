# gerenciamento de funcionario
 projeto da faculdade


Aplicação de linha de comando (CLI) desenvolvida em **Python** com arquitetura modular para gerenciamento completo de colaboradores. O sistema implementa todas as operações de um **CRUD** (*Create, Read, Update, Delete*) utilizando persistência em arquivo de texto plano (`historico.txt`), sem dependência de bibliotecas externas ou bancos de dados.

---

## Arquitetura e Organização dos Arquivos

O projeto foi estruturado na raiz em **3 arquivos principais**, separando a interface de usuário, a lógica de negócio e o armazenamento de dados:

```text
gerenciamento-de-funcionario/
├── principal.py      # Camada de interface (menu principal, loop de execução e roteamento de opções)
├── função.py       # Camada de funções (regras de negócio, validações e leitura/escrita no TXT)
├── historico.txt     # Camada de persistência (armazena os registros de forma permanente)
└── README.md         # Documentação técnica do projeto.

#Papel de cada arquivo no fluxo do sistema
principal.py (Arquivo Principal):

Ponto de entrada da aplicação.

Aciona a verificação inicial do arquivo através do módulo de funções antes de iniciar o programa.

Exibe o menu interativo no terminal em loop contínuo até que o usuário escolha encerrar.

Captura a opção desejada, trata entradas inválidas no menu e chama a função correspondente.


#função.py (Módulo de Funções):

Concentra toda a manipulação de disco e regras de negócio do sistema.

Verifica se o arquivo historico.txt já existe (arquivo_existe) e o cria automaticamente caso necessário (criar_arquivo).

Gerencia abertura, leitura (rt), acréscimo (at) e reescrita segura (wt) com codificação UTF-8.

Executa validações de entrada (CPF, tipos numéricos, sanitização de caracteres) e o cálculo automático da próxima matrícula disponível.




#historico.txt (Base de Dados):

Arquivo gerado e atualizado automaticamente pelo módulo de funções.

Cada linha representa um funcionário cadastrado, com os 6 campos separados pelo delimitador ; (ponto e vírgula).