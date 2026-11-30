# gerenciamento de funcionario

Projeto da faculdade para cadastro e gerenciamento de funcionários.

## Interface gráfica

Instale a dependência da interface e execute o módulo gráfico:

```bash
pip install -r requirements.txt
python interface.py
```

A interface gráfica tem uma tela para cada opção:

- **Início:** resumo dos cadastros e atalhos.
- **Cadastrar funcionário:** formulário para criar um cadastro.
- **Listar funcionários:** lista completa dos registros.
- **Consultar informações:** busca por matrícula, CPF ou nome.
- **Atualizar cadastro:** lista de funcionários com ação de edição.
- **Excluir funcionário:** lista de funcionários com confirmação antes de excluir.

As alterações usam o mesmo arquivo `historico.txt` do programa de terminal.
Para manter o modo de terminal, execute `python principal.py`.

O tema da interface segue a proporção visual 60/30/10: preto como base,
creme nos cartões e áreas de conteúdo, e roxo-elétrico nos botões e destaques.

## Gerar executável no Linux

Instale as dependências de build e gere um executável Linux de arquivo único:

```bash
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --onefile --windowed \
  --name GerenciamentoFuncionarios --collect-all customtkinter interface.py
```

O executável ficará em `dist/GerenciamentoFuncionarios`. Coloque
`historico.txt` na mesma pasta do executável; se ele não existir, será criado
quando a interface salvar o primeiro cadastro. O arquivo de dados fica fora do
executável para que os registros persistam entre inicializações.
