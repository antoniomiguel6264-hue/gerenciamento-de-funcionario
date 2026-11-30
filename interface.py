"""Interface gráfica para o gerenciamento de funcionários."""

from pathlib import Path
import sys
import tkinter.messagebox as messagebox

import customtkinter as ctk


PASTA_DADOS = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
ARQUIVO_FUNCIONARIOS = PASTA_DADOS / "historico.txt"
CAMPOS = ("matricula", "nome", "idade", "cargo", "cpf", "salario")
PRETO = "#0B0A0F"
PRETO_SUPERFICIE = "#17141C"
CREME = "#F4EBDD"
CREME_SOMBRA = "#E8DDCB"
ROXO_ELETRICO = "#B026FF"
ROXO_HOVER = "#9218D1"
ROXO_SUAVE = "#321A43"


def carregar_funcionarios() -> list[dict[str, str]]:
    if not ARQUIVO_FUNCIONARIOS.exists():
        return []

    funcionarios = []
    with ARQUIVO_FUNCIONARIOS.open("rt", encoding="utf-8") as arquivo:
        for numero_linha, linha in enumerate(arquivo, start=1):
            dados = linha.rstrip("\n").split(";")
            if len(dados) != len(CAMPOS):
                raise ValueError(
                    f"Registro inválido na linha {numero_linha} "
                    f"de {ARQUIVO_FUNCIONARIOS.name}."
                )
            funcionarios.append(dict(zip(CAMPOS, dados)))
    return funcionarios


def salvar_funcionarios(funcionarios: list[dict[str, str]]) -> None:
    with ARQUIVO_FUNCIONARIOS.open("wt", encoding="utf-8") as arquivo:
        for funcionario in funcionarios:
            arquivo.write(";".join(funcionario[campo] for campo in CAMPOS) + "\n")


class InterfaceFuncionarios(ctk.CTk):
    OPCOES = (
        ("Início", "inicio"),
        ("Cadastrar funcionário", "cadastrar"),
        ("Listar funcionários", "listar"),
        ("Consultar informações", "consultar"),
        ("Atualizar cadastro", "atualizar"),
        ("Excluir funcionário", "excluir"),
    )

    def __init__(self) -> None:
        super().__init__()
        self.title("Gerenciamento de Funcionários")
        self.geometry("1080x700")
        self.minsize(820, 560)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        self.configure(fg_color=PRETO)

        self.funcionarios: list[dict[str, str]] = []
        self.pagina_atual = "inicio"
        self.opcao_botoes: dict[str, ctk.CTkButton] = {}
        self.area_conteudo: ctk.CTkFrame

        self._montar_layout()
        self._carregar_dados()
        self.mostrar_pagina("inicio")

    def _montar_layout(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        menu = ctk.CTkFrame(
            self, width=235, corner_radius=0, fg_color=PRETO_SUPERFICIE
        )
        menu.grid(row=0, column=0, sticky="nsew")
        menu.grid_propagate(False)
        menu.grid_rowconfigure(8, weight=1)

        ctk.CTkLabel(
            menu,
            text="GESTÃO\nDE FUNCIONÁRIOS",
            justify="left",
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color=CREME,
        ).grid(row=0, column=0, padx=22, pady=(28, 26), sticky="w")

        for indice, (rotulo, pagina) in enumerate(self.OPCOES, start=1):
            botao = ctk.CTkButton(
                menu,
                text=rotulo,
                anchor="w",
                height=42,
                fg_color="transparent",
                text_color=CREME,
                hover_color=ROXO_SUAVE,
                command=lambda destino=pagina: self.mostrar_pagina(destino),
            )
            botao.grid(row=indice, column=0, padx=12, pady=4, sticky="ew")
            self.opcao_botoes[pagina] = botao

        ctk.CTkLabel(
            menu,
            text="Os cadastros são salvos\nem historico.txt",
            justify="left",
            text_color=CREME,
        ).grid(row=9, column=0, padx=22, pady=20, sticky="sw")

        principal = ctk.CTkFrame(self, fg_color=PRETO)
        principal.grid(row=0, column=1, padx=28, pady=24, sticky="nsew")
        principal.grid_columnconfigure(0, weight=1)
        principal.grid_rowconfigure(1, weight=1)

        self.cabecalho = ctk.CTkFrame(principal, fg_color="transparent")
        self.cabecalho.grid(row=0, column=0, pady=(0, 18), sticky="ew")
        self.cabecalho.grid_columnconfigure(0, weight=1)
        self.titulo = ctk.CTkLabel(
            self.cabecalho,
            text="",
            font=ctk.CTkFont(size=27, weight="bold"),
            text_color=CREME,
        )
        self.titulo.grid(row=0, column=0, sticky="w")
        self.subtitulo = ctk.CTkLabel(
            self.cabecalho,
            text="",
            text_color=CREME,
        )
        self.subtitulo.grid(row=1, column=0, pady=(4, 0), sticky="w")

        self.area_conteudo = ctk.CTkFrame(principal, fg_color=PRETO)
        self.area_conteudo.grid(row=1, column=0, sticky="nsew")
        self.area_conteudo.grid_columnconfigure(0, weight=1)
        self.area_conteudo.grid_rowconfigure(0, weight=1)

    def _carregar_dados(self) -> None:
        try:
            self.funcionarios = carregar_funcionarios()
        except (OSError, ValueError) as erro:
            messagebox.showerror("Erro ao carregar cadastros", str(erro), parent=self)

    def mostrar_pagina(self, pagina: str) -> None:
        self.pagina_atual = pagina
        titulos = {
            "inicio": ("Visão geral", "Resumo dos cadastros de funcionários."),
            "cadastrar": ("Cadastrar funcionário", "Preencha os dados para criar um cadastro."),
            "listar": ("Funcionários cadastrados", "Visualize todos os cadastros salvos."),
            "consultar": ("Consultar informações", "Pesquise por matrícula, CPF ou nome."),
            "atualizar": ("Atualizar cadastro", "Localize um cadastro e edite os dados."),
            "excluir": ("Excluir funcionário", "Remova um cadastro após confirmar a ação."),
        }
        titulo, subtitulo = titulos[pagina]
        self.titulo.configure(text=titulo)
        self.subtitulo.configure(text=subtitulo)

        for nome, botao in self.opcao_botoes.items():
            botao.configure(
                fg_color=ROXO_ELETRICO if nome == pagina else "transparent",
                text_color=CREME if nome == pagina else CREME,
            )

        for widget in self.area_conteudo.winfo_children():
            widget.destroy()

        paginas = {
            "inicio": self._pagina_inicio,
            "cadastrar": self._pagina_cadastrar,
            "listar": self._pagina_listar,
            "consultar": self._pagina_consultar,
            "atualizar": self._pagina_atualizar,
            "excluir": self._pagina_excluir,
        }
        paginas[pagina]()

    def _cartao(
        self, parent: ctk.CTkBaseClass, titulo: str, descricao: str | None = None
    ) -> ctk.CTkFrame:
        cartao = ctk.CTkFrame(parent, fg_color=CREME)
        cartao.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            cartao,
            text=titulo,
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=PRETO,
        ).grid(row=0, column=0, padx=20, pady=(18, 8), sticky="w")
        if descricao:
            ctk.CTkLabel(
                cartao,
                text=descricao,
                text_color=PRETO,
            ).grid(row=1, column=0, padx=20, pady=(0, 16), sticky="w")
        return cartao

    def _pagina_inicio(self) -> None:
        grade = ctk.CTkFrame(self.area_conteudo, fg_color="transparent")
        grade.grid(row=0, column=0, sticky="new")
        grade.grid_columnconfigure((0, 1), weight=1)

        for coluna, (rotulo, valor) in enumerate(
            (
                ("Total de funcionários", str(len(self.funcionarios))),
                (
                    "Cargos registrados",
                    str(len({item["cargo"].strip().lower() for item in self.funcionarios})),
                ),
            )
        ):
            cartao = ctk.CTkFrame(grade, fg_color=CREME)
            cartao.grid(row=0, column=coluna, padx=(0, 12) if coluna == 0 else 0,
                        pady=(0, 16), sticky="ew")
            ctk.CTkLabel(
                cartao, text=rotulo, text_color=PRETO
            ).pack(anchor="w", padx=20, pady=(18, 4))
            ctk.CTkLabel(
                cartao,
                text=valor,
                font=ctk.CTkFont(size=30, weight="bold"),
                text_color=ROXO_ELETRICO,
            ).pack(anchor="w", padx=20, pady=(0, 18))

        acoes = self._cartao(
            grade,
            "Acesso rápido",
            "Escolha uma ação para continuar.",
        )
        acoes.grid(row=1, column=0, columnspan=2, sticky="ew")
        botoes = ctk.CTkFrame(acoes, fg_color=CREME)
        botoes.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        for coluna, (rotulo, pagina) in enumerate(
            (
                ("Cadastrar funcionário", "cadastrar"),
                ("Listar funcionários", "listar"),
                ("Consultar informações", "consultar"),
            )
        ):
            ctk.CTkButton(
                botoes,
                text=rotulo,
                fg_color=ROXO_ELETRICO,
                hover_color=ROXO_HOVER,
                text_color=CREME,
                command=lambda destino=pagina: self.mostrar_pagina(destino),
            ).grid(row=0, column=coluna, padx=(0, 8), pady=4, sticky="ew")
            botoes.grid_columnconfigure(coluna, weight=1)

    def _pagina_cadastrar(self) -> None:
        self._formulario()

    def _pagina_listar(self) -> None:
        painel = ctk.CTkFrame(self.area_conteudo, fg_color=PRETO_SUPERFICIE)
        painel.grid(row=0, column=0, sticky="nsew")
        painel.grid_columnconfigure(0, weight=1)
        painel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(
            painel,
            text=f"{len(self.funcionarios)} funcionário(s)",
            text_color=CREME,
        ).grid(row=0, column=0, padx=18, pady=14, sticky="w")
        self._lista_funcionarios(painel, 1, permitir_selecao=False)

    def _pagina_consultar(self) -> None:
        painel = self._cartao(self.area_conteudo, "Buscar funcionário")
        painel.grid(row=0, column=0, sticky="new")
        busca = ctk.CTkEntry(
            painel,
            placeholder_text="Digite matrícula, CPF ou parte do nome",
            height=40,
            fg_color=CREME,
            border_color=PRETO_SUPERFICIE,
            text_color=PRETO,
            placeholder_text_color=PRETO_SUPERFICIE,
        )
        busca.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        resultado = ctk.CTkScrollableFrame(
            painel,
            height=330,
            label_text="Resultados",
            fg_color=CREME,
            label_fg_color=CREME_SOMBRA,
            label_text_color=PRETO,
            scrollbar_button_color=ROXO_ELETRICO,
            scrollbar_button_hover_color=ROXO_HOVER,
        )
        resultado.grid(row=3, column=0, padx=12, pady=(0, 12), sticky="ew")
        resultado.grid_columnconfigure(0, weight=1)

        def pesquisar() -> None:
            for widget in resultado.winfo_children():
                widget.destroy()
            termo = busca.get().strip().lower()
            encontrados = [
                funcionario
                for funcionario in self.funcionarios
                if termo
                and (
                    termo in funcionario["matricula"].lower()
                    or termo in funcionario["cpf"].lower()
                    or termo in funcionario["nome"].lower()
                )
            ]
            if not encontrados:
                ctk.CTkLabel(
                    resultado,
                    text="Digite um termo de busca."
                    if not termo
                    else "Nenhum funcionário encontrado.",
                    text_color=PRETO,
                ).grid(row=0, column=0, padx=12, pady=18)
                return
            for indice, funcionario in enumerate(encontrados):
                self._cartao_funcionario(
                    resultado, funcionario, indice, mostrar_detalhes=True
                )

        busca.bind(
            "<KeyRelease>",
            lambda evento: pesquisar() if evento.widget == busca else None,
        )
        ctk.CTkButton(
            painel,
            text="Pesquisar",
            command=pesquisar,
            fg_color=ROXO_ELETRICO,
            hover_color=ROXO_HOVER,
            text_color=CREME,
        ).grid(
            row=4, column=0, padx=20, pady=(0, 18), sticky="e"
        )
        pesquisar()

    def _pagina_atualizar(self) -> None:
        painel = ctk.CTkFrame(self.area_conteudo, fg_color=PRETO_SUPERFICIE)
        painel.grid(row=0, column=0, sticky="nsew")
        painel.grid_columnconfigure(0, weight=1)
        painel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(
            painel,
            text="Selecione um funcionário para abrir o formulário de edição.",
            text_color=CREME,
        ).grid(row=0, column=0, padx=18, pady=14, sticky="w")
        self._lista_funcionarios(
            painel, 1, permitir_selecao=True, acao="atualizar"
        )

    def _pagina_excluir(self) -> None:
        painel = ctk.CTkFrame(self.area_conteudo, fg_color=PRETO_SUPERFICIE)
        painel.grid(row=0, column=0, sticky="nsew")
        painel.grid_columnconfigure(0, weight=1)
        painel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(
            painel,
            text="A exclusão é permanente e pede confirmação.",
            text_color=CREME,
        ).grid(row=0, column=0, padx=18, pady=14, sticky="w")
        self._lista_funcionarios(painel, 1, permitir_selecao=True, acao="excluir")

    def _lista_funcionarios(
        self,
        parent: ctk.CTkBaseClass,
        linha: int,
        permitir_selecao: bool,
        acao: str = "",
    ) -> None:
        lista = ctk.CTkScrollableFrame(
            parent,
            label_text="Cadastros",
            fg_color=CREME,
            label_fg_color=CREME_SOMBRA,
            label_text_color=PRETO,
            scrollbar_button_color=ROXO_ELETRICO,
            scrollbar_button_hover_color=ROXO_HOVER,
        )
        lista.grid(row=linha, column=0, padx=12, pady=(0, 12), sticky="nsew")
        lista.grid_columnconfigure(0, weight=1)
        if not self.funcionarios:
            ctk.CTkLabel(
                lista, text="Nenhum funcionário cadastrado.", text_color=PRETO
            ).grid(row=0, column=0, padx=12, pady=20)
            return
        for indice, funcionario in enumerate(self.funcionarios):
            self._cartao_funcionario(
                lista,
                funcionario,
                indice,
                permitir_selecao=permitir_selecao,
                acao=acao,
            )

    def _cartao_funcionario(
        self,
        parent: ctk.CTkBaseClass,
        funcionario: dict[str, str],
        indice: int,
        mostrar_detalhes: bool = False,
        permitir_selecao: bool = False,
        acao: str = "",
    ) -> None:
        cartao = ctk.CTkFrame(parent, fg_color=CREME_SOMBRA)
        cartao.grid(row=indice, column=0, padx=5, pady=5, sticky="ew")
        cartao.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            cartao,
            text=funcionario["nome"],
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=PRETO,
        ).grid(row=0, column=0, padx=16, pady=(12, 2), sticky="w")
        resumo = (
            f'Matrícula {funcionario["matricula"]}  •  {funcionario["cargo"]}  •  '
            f'{funcionario["idade"]} anos'
        )
        ctk.CTkLabel(
            cartao, text=resumo, text_color=PRETO
        ).grid(row=1, column=0, padx=16, pady=(0, 12), sticky="w")
        if mostrar_detalhes:
            ctk.CTkLabel(
                cartao,
                text=f'CPF: {funcionario["cpf"]}    |    '
                f'Salário: R$ {self._formatar_salario(funcionario["salario"])}',
                anchor="w",
                text_color=PRETO,
            ).grid(row=2, column=0, padx=16, pady=(0, 12), sticky="w")
        if permitir_selecao:
            rotulo = "Editar" if acao == "atualizar" else "Excluir"
            ctk.CTkButton(
                cartao,
                text=rotulo,
                width=100,
                fg_color=ROXO_ELETRICO,
                hover_color=ROXO_HOVER,
                text_color=CREME,
                command=lambda item=funcionario: self._executar_acao(item, acao),
            ).grid(row=0, column=1, rowspan=2, padx=14, pady=8)

    @staticmethod
    def _formatar_salario(valor: str) -> str:
        try:
            return f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except ValueError:
            return valor

    def _executar_acao(self, funcionario: dict[str, str], acao: str) -> None:
        if acao == "atualizar":
            self._formulario(funcionario)
        elif acao == "excluir":
            self._excluir_funcionario(funcionario)

    def _formulario(
        self, funcionario: dict[str, str] | None = None
    ) -> None:
        painel = self._cartao(
            self.area_conteudo,
            "Dados do funcionário",
            "Todos os campos são obrigatórios.",
        )
        painel.grid(row=0, column=0, sticky="new")
        campos = (
            ("Nome", "nome"),
            ("Idade", "idade"),
            ("Cargo", "cargo"),
            ("CPF", "cpf"),
            ("Salário", "salario"),
        )
        entradas: dict[str, ctk.CTkEntry] = {}
        for indice, (rotulo, campo) in enumerate(campos, start=2):
            ctk.CTkLabel(painel, text=rotulo, text_color=PRETO).grid(
                row=indice, column=0, padx=20, pady=(5, 2), sticky="w"
            )
            entrada = ctk.CTkEntry(
                painel,
                placeholder_text=rotulo,
                height=38,
                fg_color=CREME,
                border_color=PRETO_SUPERFICIE,
                text_color=PRETO,
                placeholder_text_color=PRETO_SUPERFICIE,
            )
            entrada.grid(row=indice, column=0, padx=20, pady=(0, 5), sticky="ew")
            if funcionario:
                entrada.insert(0, funcionario[campo])
            if funcionario and campo == "cpf":
                entrada.configure(state="disabled")
            entradas[campo] = entrada

        mensagem = ctk.CTkLabel(painel, text="", text_color=ROXO_ELETRICO)
        mensagem.grid(row=7, column=0, padx=20, pady=(6, 0), sticky="w")

        def salvar() -> None:
            nome = entradas["nome"].get().strip().replace(";", "")
            cargo = entradas["cargo"].get().strip().replace(";", "")
            cpf = (
                funcionario["cpf"]
                if funcionario
                else entradas["cpf"].get().replace(".", "").replace("-", "").strip()
            )
            try:
                idade = int(entradas["idade"].get().strip())
                salario = float(entradas["salario"].get().strip().replace(",", "."))
            except ValueError:
                mensagem.configure(text="Informe uma idade inteira e um salário válido.")
                return
            if not nome or not cargo:
                mensagem.configure(text="Nome e cargo são obrigatórios.")
                return
            if idade < 1 or salario < 0:
                mensagem.configure(text="Idade deve ser positiva e salário não negativo.")
                return
            if len(cpf) != 11 or not cpf.isdigit():
                mensagem.configure(text="Informe um CPF com 11 números.")
                return

            if funcionario:
                atualizado = {
                    **funcionario,
                    "nome": nome,
                    "idade": str(idade),
                    "cargo": cargo,
                    "salario": str(salario),
                }
                novos_dados = [
                    atualizado
                    if item["matricula"] == funcionario["matricula"]
                    else item
                    for item in self.funcionarios
                ]
            else:
                try:
                    proxima_matricula = max(
                        (int(item["matricula"]) for item in self.funcionarios),
                        default=1000,
                    ) + 1
                except ValueError:
                    mensagem.configure(
                        text="Não foi possível gerar uma matrícula: há um cadastro inválido."
                    )
                    return
                novo = {
                    "matricula": str(proxima_matricula),
                    "nome": nome,
                    "idade": str(idade),
                    "cargo": cargo,
                    "cpf": cpf,
                    "salario": str(salario),
                }
                novos_dados = [*self.funcionarios, novo]

            try:
                salvar_funcionarios(novos_dados)
            except OSError as erro:
                mensagem.configure(text=f"Erro ao salvar: {erro}")
                return
            self.funcionarios = novos_dados
            messagebox.showinfo(
                "Cadastro salvo",
                "Os dados foram salvos com sucesso.",
                parent=self,
            )
            self.mostrar_pagina("listar" if funcionario else "inicio")

        ctk.CTkButton(
            painel,
            text="Salvar cadastro",
            command=salvar,
            fg_color=ROXO_ELETRICO,
            hover_color=ROXO_HOVER,
            text_color=CREME,
        ).grid(
            row=8, column=0, padx=20, pady=18, sticky="e"
        )

    def _excluir_funcionario(self, funcionario: dict[str, str]) -> None:
        confirmar = messagebox.askyesno(
            "Confirmar exclusão",
            f'Deseja excluir o cadastro de {funcionario["nome"]} '
            f'(matrícula {funcionario["matricula"]})?',
            parent=self,
        )
        if not confirmar:
            return

        restantes = [
            item
            for item in self.funcionarios
            if item["matricula"] != funcionario["matricula"]
        ]
        try:
            salvar_funcionarios(restantes)
        except OSError as erro:
            messagebox.showerror("Erro ao excluir", str(erro), parent=self)
            return
        self.funcionarios = restantes
        self.mostrar_pagina("excluir")
        messagebox.showinfo(
            "Cadastro excluído", "O funcionário foi removido.", parent=self
        )


if __name__ == "__main__":
    InterfaceFuncionarios().mainloop()
