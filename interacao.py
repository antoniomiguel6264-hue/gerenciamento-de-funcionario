import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import operacao
import modais
from view_clientes import PainelClientes
from tema import (
    COR_PRETO_BG, COR_PRETO_SHELL, COR_PRETO_CARD,
    COR_CREME, COR_CREME_HOVER, COR_TEXTO_PRETO,
    COR_LIMAO, COR_LIMAO_HOVER, COR_ALERTA, COR_ALERTA_HOVER,
    ESTILO_CARD, ESTILO_INPUT
)

ctk.set_appearance_mode('dark')
BANCO = 'empresa.db'


class AppFuncionarios(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title('Dashboard Empresarial — RH & Clientes')
        self.geometry('1240x750')
        self.minsize(1120, 680)
        self.configure(fg_color=COR_PRETO_BG)

        self.modulo_atual = 'RH'
        self.matricula_selecionada = None
        self.mapa_cargos = operacao.listar_cargos_gui(BANCO)
        self.cache_registros = {}

        self.shell = ctk.CTkFrame(
            self, fg_color=COR_PRETO_SHELL, corner_radius=22,
            border_width=1, border_color='#242424'
        )
        self.shell.pack(fill='both', expand=True, padx=16, pady=16)

        self.shell.grid_columnconfigure(0, weight=0)
        self.shell.grid_columnconfigure(1, weight=1)
        self.shell.grid_rowconfigure(0, weight=1)

        # Container do Módulo RH
        self.container_rh = ctk.CTkFrame(self.shell, fg_color='transparent')
        self.container_rh.grid_columnconfigure(0, weight=3)
        self.container_rh.grid_columnconfigure(1, weight=2)
        self.container_rh.grid_rowconfigure(0, weight=1)

        # Container do Módulo Clientes (view_clientes.py)
        self.container_clientes = PainelClientes(self.shell, banco=BANCO)

        self._montar_sidebar()
        self._montar_coluna_central_rh()
        self._montar_coluna_direita_rh()

        self.atualizar_tudo()
        self.alternar_modulo('RH')

    # =================================================================
    # SIDEBAR COM ALTERNÂNCIA DE MÓDULOS (RH / CLI)
    # =================================================================
    def _montar_sidebar(self):
        sidebar = ctk.CTkFrame(self.shell, width=76, fg_color=COR_CREME, corner_radius=18)
        sidebar.grid(row=0, column=0, sticky='ns', padx=(10, 8), pady=10)
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar, text='ERP', font=ctk.CTkFont(size=18, weight='bold'), text_color=COR_TEXTO_PRETO
        ).pack(pady=(18, 16))

        # Botão Módulo RH (Funcionários)
        self.btn_mod_rh = ctk.CTkButton(
            sidebar, text='RH', width=54, height=42, fg_color=COR_LIMAO,
            hover_color=COR_LIMAO_HOVER, text_color=COR_TEXTO_PRETO,
            font=ctk.CTkFont(size=15, weight='bold'), corner_radius=12,
            command=lambda: self.alternar_modulo('RH')
        )
        self.btn_mod_rh.pack(pady=5)

        # Botão Módulo Clientes
        self.btn_mod_cli = ctk.CTkButton(
            sidebar, text='CLI', width=54, height=42, fg_color=COR_PRETO_SHELL,
            hover_color='#2A2A2A', text_color=COR_CREME,
            font=ctk.CTkFont(size=14, weight='bold'), corner_radius=12,
            command=lambda: self.alternar_modulo('CLI')
        )
        self.btn_mod_cli.pack(pady=5)

        ctk.CTkFrame(sidebar, width=42, height=1, fg_color='#CFC7B8').pack(pady=10)

        # Ação Contextual: Novo Registro
        self.btn_nav_novo = ctk.CTkButton(
            sidebar, text='+', width=54, height=42, fg_color=COR_PRETO_SHELL,
            hover_color='#2A2A2A', text_color=COR_CREME,
            font=ctk.CTkFont(size=22, weight='bold'), corner_radius=12,
            command=self.acao_sidebar_novo
        )
        self.btn_nav_novo.pack(pady=6)

        # Ações Exclusivas do Módulo RH
        self.btn_nav_cargos = ctk.CTkButton(
            sidebar, text='$', width=54, height=42, fg_color=COR_PRETO_SHELL,
            hover_color='#2A2A2A', text_color=COR_LIMAO,
            font=ctk.CTkFont(size=18, weight='bold'), corner_radius=12,
            command=self.abrir_gestao_cargos
        )
        self.btn_nav_cargos.pack(pady=6)

        self.btn_nav_clt = ctk.CTkButton(
            sidebar, text='CLT', width=54, height=42, fg_color=COR_PRETO_SHELL,
            hover_color='#2A2A2A', text_color=COR_LIMAO,
            font=ctk.CTkFont(size=13, weight='bold'), corner_radius=12,
            command=self.abrir_dossie_clt
        )
        self.btn_nav_clt.pack(pady=6)

        ctk.CTkButton(
            sidebar, text='↻', width=54, height=42, fg_color='transparent',
            hover_color=COR_CREME_HOVER, text_color=COR_TEXTO_PRETO,
            font=ctk.CTkFont(size=20, weight='bold'), command=self.acao_sidebar_atualizar
        ).pack(side='bottom', pady=16)

    def alternar_modulo(self, modulo):
        self.modulo_atual = modulo
        if modulo == 'RH':
            self.container_clientes.grid_forget()
            self.container_rh.grid(row=0, column=1, sticky='nsew')

            self.btn_mod_rh.configure(fg_color=COR_LIMAO, hover_color=COR_LIMAO_HOVER, text_color=COR_TEXTO_PRETO)
            self.btn_mod_cli.configure(fg_color=COR_PRETO_SHELL, hover_color='#2A2A2A', text_color=COR_CREME)

            self.btn_nav_cargos.pack(pady=6)
            self.btn_nav_clt.pack(pady=6)
            self.atualizar_tudo()
        else:
            self.container_rh.grid_forget()
            self.container_clientes.grid(row=0, column=1, sticky='nsew')

            self.btn_mod_cli.configure(fg_color=COR_LIMAO, hover_color=COR_LIMAO_HOVER, text_color=COR_TEXTO_PRETO)
            self.btn_mod_rh.configure(fg_color=COR_PRETO_SHELL, hover_color='#2A2A2A', text_color=COR_CREME)

            self.btn_nav_cargos.pack_forget()
            self.btn_nav_clt.pack_forget()
            self.container_clientes.atualizar_tudo()

    def acao_sidebar_novo(self):
        if self.modulo_atual == 'RH':
            self.preparar_novo_cadastro()
        else:
            self.container_clientes.preparar_novo()

    def acao_sidebar_atualizar(self):
        if self.modulo_atual == 'RH':
            self.focar_dashboard()
        else:
            self.container_clientes.focar_painel()

    # =================================================================
    # MÓDULO RH — COLUNA CENTRAL
    # =================================================================
    def _montar_coluna_central_rh(self):
        centro = ctk.CTkFrame(self.container_rh, fg_color='transparent')
        centro.grid(row=0, column=0, sticky='nsew', padx=8, pady=12)
        centro.grid_rowconfigure(2, weight=1)
        centro.grid_columnconfigure(0, weight=1)

        topbar = ctk.CTkFrame(centro, fg_color='transparent')
        topbar.grid(row=0, column=0, sticky='ew', pady=(4, 12))

        ctk.CTkLabel(
            topbar, text='Dashboard de Pessoal & CLT',
            font=ctk.CTkFont(size=22, weight='bold'), text_color=COR_CREME
        ).pack(side='left')

        self.entry_busca = ctk.CTkEntry(
            topbar, width=290,
            placeholder_text='🔍 Nome, matrícula, CPF, e-mail ou tel...',
            **{**ESTILO_INPUT, 'height': 36, 'corner_radius': 10}
        )
        self.entry_busca.pack(side='right')
        self.entry_busca.bind('<KeyRelease>', lambda e: self.carregar_tabela())

        # Banner Hero
        banner = ctk.CTkFrame(centro, height=150, **ESTILO_CARD)
        banner.configure(corner_radius=18)
        banner.grid(row=1, column=0, sticky='ew', pady=(0, 14))
        banner.grid_propagate(False)

        banner_esq = ctk.CTkFrame(banner, fg_color='transparent')
        banner_esq.pack(side='left', fill='both', expand=True, padx=22, pady=18)

        ctk.CTkLabel(
            banner_esq, text='Painel Administrativo,',
            font=ctk.CTkFont(size=20, weight='bold'), text_color=COR_CREME
        ).pack(anchor='w')
        ctk.CTkLabel(
            banner_esq, text='Folha Salarial, Encargos & Direitos CLT',
            font=ctk.CTkFont(size=15, weight='bold'), text_color=COR_LIMAO
        ).pack(anchor='w', pady=(0, 10))
        ctk.CTkLabel(
            banner_esq,
            text=f"{datetime.now().strftime('%d %B %Y').upper()}   •   DUPLO CLIQUE NA TABELA PARA HOLERITE",
            font=ctk.CTkFont(size=10, weight='bold'), text_color='#A09B90'
        ).pack(anchor='w')

        banner_dir = ctk.CTkFrame(banner, fg_color=COR_CREME, corner_radius=14)
        banner_dir.pack(side='right', padx=20, pady=20)

        col_m1 = ctk.CTkFrame(banner_dir, fg_color='transparent')
        col_m1.pack(side='left', padx=18, pady=12)
        self.lbl_banner_qtd = ctk.CTkLabel(
            col_m1, text='0', font=ctk.CTkFont(size=24, weight='bold'), text_color=COR_TEXTO_PRETO
        )
        self.lbl_banner_qtd.pack()
        ctk.CTkLabel(col_m1, text='ativos', font=ctk.CTkFont(size=11, weight='bold'), text_color='#4A4742').pack()

        ctk.CTkFrame(banner_dir, width=1, height=40, fg_color='#CFC7B8').pack(side='left')

        col_m2 = ctk.CTkFrame(banner_dir, fg_color='transparent')
        col_m2.pack(side='left', padx=18, pady=12)
        self.lbl_banner_cargos = ctk.CTkLabel(
            col_m2, text='0', font=ctk.CTkFont(size=24, weight='bold'), text_color=COR_TEXTO_PRETO
        )
        self.lbl_banner_cargos.pack()
        ctk.CTkLabel(col_m2, text='cargos', font=ctk.CTkFont(size=11, weight='bold'), text_color='#4A4742').pack()

        # Cards Inferiores
        inferior = ctk.CTkFrame(centro, fg_color='transparent')
        inferior.grid(row=2, column=0, sticky='nsew')
        inferior.grid_columnconfigure(0, weight=2)
        inferior.grid_columnconfigure(1, weight=3)
        inferior.grid_rowconfigure(0, weight=1)

        card_consumo = ctk.CTkFrame(inferior, **ESTILO_CARD)
        card_consumo.configure(corner_radius=16)
        card_consumo.grid(row=0, column=0, sticky='nsew', padx=(0, 8))

        header_orc = ctk.CTkFrame(card_consumo, fg_color='transparent')
        header_orc.pack(fill='x', padx=16, pady=(14, 8))
        ctk.CTkLabel(
            header_orc, text='Folha por\nCargo', justify='left',
            font=ctk.CTkFont(size=15, weight='bold'), text_color=COR_CREME
        ).pack(side='left')
        ctk.CTkLabel(header_orc, text='⚡', font=ctk.CTkFont(size=18), text_color=COR_LIMAO).pack(side='right')

        self.frame_barras = ctk.CTkFrame(card_consumo, fg_color='transparent')
        self.frame_barras.pack(fill='both', expand=True, padx=16, pady=4)

        pilula_total = ctk.CTkFrame(card_consumo, fg_color=COR_CREME, corner_radius=12)
        pilula_total.pack(fill='x', padx=14, pady=14)
        self.lbl_total_mensal = ctk.CTkLabel(
            pilula_total, text='Bruto: R$ 0,00 / mês',
            font=ctk.CTkFont(size=14, weight='bold'), text_color=COR_TEXTO_PRETO
        )
        self.lbl_total_mensal.pack(pady=(8, 0))
        self.lbl_custo_encargos = ctk.CTkLabel(
            pilula_total, text='Custo c/ Encargos: R$ 0,00',
            font=ctk.CTkFont(size=11, weight='bold'), text_color='#2E5A00'
        )
        self.lbl_custo_encargos.pack(pady=(1, 8))

        # Card Tabela
        card_tabela = ctk.CTkFrame(inferior, **ESTILO_CARD)
        card_tabela.configure(corner_radius=16)
        card_tabela.grid(row=0, column=1, sticky='nsew', padx=(8, 0))

        topo_tab = ctk.CTkFrame(card_tabela, fg_color='transparent')
        topo_tab.pack(fill='x', padx=16, pady=(14, 6))
        ctk.CTkLabel(
            topo_tab, text='Quadro de Colaboradores',
            font=ctk.CTkFont(size=14, weight='bold'), text_color=COR_LIMAO
        ).pack(side='left')
        ctk.CTkButton(
            topo_tab, text='Ver Holerite CLT', width=110, height=24,
            fg_color=COR_LIMAO, hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO, font=ctk.CTkFont(size=10, weight='bold'),
            corner_radius=8, command=self.abrir_dossie_clt
        ).pack(side='right')

        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            'Treeview', background=COR_PRETO_CARD, foreground=COR_CREME,
            rowheight=28, fieldbackground=COR_PRETO_CARD, borderwidth=0, font=('Segoe UI', 9)
        )
        style.map('Treeview', background=[('selected', COR_LIMAO)], foreground=[('selected', COR_TEXTO_PRETO)])
        style.configure(
            'Treeview.Heading', background=COR_CREME, foreground=COR_TEXTO_PRETO,
            font=('Segoe UI', 9, 'bold'), relief='flat'
        )
        style.map('Treeview.Heading', background=[('active', COR_CREME_HOVER)])

        colunas = ('Mat.', 'Nome', 'Cargo', 'Regime', 'Salário')
        self.tabela = ttk.Treeview(card_tabela, columns=colunas, show='headings')
        larguras = {'Mat.': 48, 'Nome': 125, 'Cargo': 115, 'Regime': 62, 'Salário': 88}
        for col in colunas:
            self.tabela.heading(col, text=col)
            self.tabela.column(col, width=larguras[col], anchor='center')

        self.tabela.pack(fill='both', expand=True, padx=10, pady=(0, 12))
        self.tabela.bind('<<TreeviewSelect>>', self.ao_selecionar_linha)
        self.tabela.bind('<Double-1>', lambda e: self.abrir_dossie_clt())

    # =================================================================
    # MÓDULO RH — COLUNA DIREITA
    # =================================================================
    def _criar_campo(self, parent, rotulo, placeholder):
        card = ctk.CTkFrame(parent, **ESTILO_CARD)
        card.pack(fill='x', pady=3)
        ctk.CTkLabel(
            card, text=rotulo, font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME
        ).pack(anchor='w', padx=12, pady=(5, 0))
        entry = ctk.CTkEntry(card, placeholder_text=placeholder, **ESTILO_INPUT)
        entry.pack(fill='x', padx=10, pady=(2, 7))
        return entry

    def _montar_coluna_direita_rh(self):
        direita = ctk.CTkFrame(self.container_rh, fg_color='transparent')
        direita.grid(row=0, column=1, sticky='nsew', padx=(8, 14), pady=12)
        direita.grid_rowconfigure(1, weight=1)
        direita.grid_columnconfigure(0, weight=1)

        header_dir = ctk.CTkFrame(direita, fg_color='transparent')
        header_dir.grid(row=0, column=0, sticky='ew', pady=(4, 6))
        self.lbl_titulo_form = ctk.CTkLabel(
            header_dir, text='Novo Cadastro', font=ctk.CTkFont(size=18, weight='bold'), text_color=COR_CREME
        )
        self.lbl_titulo_form.pack(side='left')
        self.lbl_badge_mat = ctk.CTkLabel(
            header_dir, text='AUTO ID', font=ctk.CTkFont(size=11, weight='bold'),
            fg_color=COR_LIMAO, text_color=COR_TEXTO_PRETO, corner_radius=8, padx=8, pady=2
        )
        self.lbl_badge_mat.pack(side='right')

        scroll = ctk.CTkScrollableFrame(
            direita, fg_color='transparent',
            scrollbar_button_color='#2C2C2C', scrollbar_button_hover_color=COR_LIMAO
        )
        scroll.grid(row=1, column=0, sticky='nsew')

        self.entry_nome = self._criar_campo(scroll, 'Nome Completo', 'Ex: Ana Silva')

        c_cargo = ctk.CTkFrame(scroll, **ESTILO_CARD)
        c_cargo.pack(fill='x', pady=3)
        topo_cargo = ctk.CTkFrame(c_cargo, fg_color='transparent')
        topo_cargo.pack(fill='x', padx=12, pady=(5, 0))
        ctk.CTkLabel(
            topo_cargo, text='Cargo (Tabela Salarial)', font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME
        ).pack(side='left')
        ctk.CTkButton(
            topo_cargo, text='+ Editar Pisos', width=82, height=18, fg_color='transparent',
            hover_color='#2C2C2C', text_color=COR_LIMAO, font=ctk.CTkFont(size=10, weight='bold'),
            command=self.abrir_gestao_cargos
        ).pack(side='right')

        nomes_cargos = list(self.mapa_cargos.keys()) or ['Sem cargos']
        self.combo_cargo = ctk.CTkOptionMenu(
            c_cargo, values=nomes_cargos, fg_color=COR_CREME, button_color=COR_LIMAO,
            button_hover_color=COR_LIMAO_HOVER, text_color=COR_TEXTO_PRETO,
            dropdown_fg_color=COR_PRETO_CARD, dropdown_text_color=COR_CREME,
            height=30, command=self.ao_mudar_cargo
        )
        self.combo_cargo.pack(fill='x', padx=10, pady=(2, 7))

        c_duplo1 = ctk.CTkFrame(scroll, fg_color='transparent')
        c_duplo1.pack(fill='x', pady=3)
        c_duplo1.grid_columnconfigure(0, weight=1)
        c_duplo1.grid_columnconfigure(1, weight=2)

        c_idade = ctk.CTkFrame(c_duplo1, **ESTILO_CARD)
        c_idade.grid(row=0, column=0, sticky='ew', padx=(0, 3))
        ctk.CTkLabel(c_idade, text='Idade', font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(anchor='w', padx=10, pady=(5, 0))
        self.entry_idade = ctk.CTkEntry(c_idade, placeholder_text='28', **ESTILO_INPUT)
        self.entry_idade.pack(fill='x', padx=8, pady=(2, 7))

        c_sal = ctk.CTkFrame(c_duplo1, **ESTILO_CARD)
        c_sal.grid(row=0, column=1, sticky='ew', padx=(3, 0))
        ctk.CTkLabel(c_sal, text='Piso Salarial (Auto)', font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_LIMAO).pack(anchor='w', padx=10, pady=(5, 0))
        self.lbl_salario_auto = ctk.CTkLabel(
            c_sal, text='R$ 0,00', height=30, fg_color='#252525',
            text_color=COR_LIMAO, font=ctk.CTkFont(size=12, weight='bold'), corner_radius=6
        )
        self.lbl_salario_auto.pack(fill='x', padx=8, pady=(2, 7))

        c_clt = ctk.CTkFrame(scroll, **ESTILO_CARD)
        c_clt.pack(fill='x', pady=3)
        linha_clt = ctk.CTkFrame(c_clt, fg_color='transparent')
        linha_clt.pack(fill='x', padx=10, pady=(6, 7))
        linha_clt.grid_columnconfigure(0, weight=1)
        linha_clt.grid_columnconfigure(1, weight=1)

        col_adm = ctk.CTkFrame(linha_clt, fg_color='transparent')
        col_adm.grid(row=0, column=0, sticky='ew', padx=(0, 4))
        ctk.CTkLabel(col_adm, text='Admissão', font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(anchor='w')
        self.entry_admissao = ctk.CTkEntry(col_adm, placeholder_text='DD/MM/AAAA', **ESTILO_INPUT)
        self.entry_admissao.insert(0, datetime.now().strftime('%d/%m/%Y'))
        self.entry_admissao.pack(fill='x', pady=(2, 0))

        col_reg = ctk.CTkFrame(linha_clt, fg_color='transparent')
        col_reg.grid(row=0, column=1, sticky='ew', padx=(4, 0))
        ctk.CTkLabel(col_reg, text='Regime', font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(anchor='w')
        self.combo_regime = ctk.CTkOptionMenu(
            col_reg, values=['CLT', 'Estágio'], fg_color=COR_CREME,
            button_color=COR_LIMAO, button_hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO, height=30
        )
        self.combo_regime.pack(fill='x', pady=(2, 0))

        self.var_vt = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            c_clt, text='Optante Vale-Transporte (Desconto legal de 6%)',
            variable=self.var_vt, font=ctk.CTkFont(size=11), text_color=COR_CREME,
            fg_color=COR_LIMAO, hover_color=COR_LIMAO_HOVER, checkmark_color=COR_TEXTO_PRETO
        ).pack(anchor='w', padx=12, pady=(0, 8))

        self.entry_cpf = self._criar_campo(scroll, 'CPF (11 dígitos)', 'Somente números')
        self.entry_telefone = self._criar_campo(scroll, 'Telefone / WhatsApp', '(87) 99999-0000')
        self.entry_email = self._criar_campo(scroll, 'E-mail Corporativo / Pessoal', 'ana.silva@empresa.com')
        self.entry_endereco = self._criar_campo(scroll, 'Endereço Residencial', 'Rua, Nº, Bairro - Cidade/UF')

        rodape = ctk.CTkFrame(direita, fg_color='transparent')
        rodape.grid(row=2, column=0, sticky='ew', pady=(8, 0))

        self.btn_principal = ctk.CTkButton(
            rodape, text='Cadastrar Funcionário', height=36, fg_color=COR_LIMAO,
            hover_color=COR_LIMAO_HOVER, text_color=COR_TEXTO_PRETO,
            font=ctk.CTkFont(size=13, weight='bold'), corner_radius=10,
            command=self.acao_salvar_ou_atualizar
        )
        self.btn_principal.pack(fill='x', pady=(0, 6))

        sub_btns = ctk.CTkFrame(rodape, fg_color='transparent')
        sub_btns.pack(fill='x')
        self.btn_excluir = ctk.CTkButton(
            sub_btns, text='Excluir', height=30, fg_color=COR_ALERTA,
            hover_color=COR_ALERTA_HOVER, text_color=COR_CREME,
            font=ctk.CTkFont(size=12, weight='bold'), corner_radius=10,
            state='disabled', command=self.acao_excluir
        )
        self.btn_excluir.pack(side='left', fill='x', expand=True, padx=(0, 4))

        ctk.CTkButton(
            sub_btns, text='Limpar', height=30, fg_color=COR_CREME,
            hover_color=COR_CREME_HOVER, text_color=COR_TEXTO_PRETO,
            font=ctk.CTkFont(size=12, weight='bold'), corner_radius=10,
            command=self.limpar_formulario
        ).pack(side='right', fill='x', expand=True, padx=(4, 0))

        ctk.CTkLabel(
            rodape, text='Membros Recentes', font=ctk.CTkFont(size=14, weight='bold'), text_color=COR_CREME
        ).pack(anchor='w', pady=(10, 4))

        self.frame_membros = ctk.CTkFrame(rodape, fg_color='transparent')
        self.frame_membros.pack(fill='x')

        if nomes_cargos:
            self.ao_mudar_cargo(self.combo_cargo.get())

    # =================================================================
    # AÇÕES E ATUALIZAÇÕES DO MÓDULO RH
    # =================================================================
    def abrir_dossie_clt(self):
        modais.exibir_modal_clt(self, self.matricula_selecionada, BANCO)

    def abrir_gestao_cargos(self):
        def ao_salvar_cargo(novo_mapa):
            self.mapa_cargos = novo_mapa
            nomes = list(novo_mapa.keys())
            if nomes:
                self.combo_cargo.configure(values=nomes)
                if self.combo_cargo.get() not in nomes:
                    self.combo_cargo.set(nomes[0])
                self.ao_mudar_cargo(self.combo_cargo.get())
            self.atualizar_tudo()

        modais.exibir_modal_cargos(self, ao_salvar_cargo, BANCO)

    def ao_mudar_cargo(self, cargo_escolhido):
        salario = self.mapa_cargos.get(cargo_escolhido, 0.0)
        self.lbl_salario_auto.configure(text=f'R$ {salario:,.2f}')
        if 'estagi' in cargo_escolhido.lower():
            self.combo_regime.set('Estágio')
            self.var_vt.set(False)
        else:
            self.combo_regime.set('CLT')

    def atualizar_tudo(self):
        self.mapa_cargos = operacao.listar_cargos_gui(BANCO)
        self.carregar_tabela()
        self.atualizar_orcamento()
        self.atualizar_membros_recentes()

    def carregar_tabela(self):
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        registros = operacao.consultar_gui(self.entry_busca.get(), BANCO)
        self.cache_registros = {}
        for reg in registros:
            self.cache_registros[str(reg[0])] = reg
            self.tabela.insert('', 'end', values=(reg[0], reg[1], reg[3], reg[10], f'R$ {float(reg[5]):,.2f}'))

    def atualizar_orcamento(self):
        dados = operacao.orcamento_gui(BANCO)
        self.lbl_banner_qtd.configure(text=str(dados['total_funcionarios']))
        self.lbl_banner_cargos.configure(text=str(len(dados['por_cargo'])))
        self.lbl_total_mensal.configure(text=f"Bruto: R$ {dados['total_mensal']:,.2f} / mês")
        self.lbl_custo_encargos.configure(text=f"Custo c/ Encargos: R$ {dados['custo_real_mensal']:,.2f}")

        for widget in self.frame_barras.winfo_children():
            widget.destroy()

        if not dados['por_cargo']:
            ctk.CTkLabel(self.frame_barras, text='Sem dados cadastrados.', text_color='#8E8A82').pack(pady=20)
            return

        for item in dados['por_cargo'][:4]:
            linha = ctk.CTkFrame(self.frame_barras, fg_color='transparent')
            linha.pack(fill='x', pady=4)
            topo = ctk.CTkFrame(linha, fg_color='transparent')
            topo.pack(fill='x')
            ctk.CTkLabel(topo, text=item['cargo'][:16], font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(side='left')
            ctk.CTkLabel(topo, text=f"{item['percentual']:.0f}%", font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_LIMAO).pack(side='right')
            barra = ctk.CTkProgressBar(linha, height=8, fg_color='#2B2B2B', progress_color=COR_LIMAO, corner_radius=4)
            barra.pack(fill='x', pady=(2, 0))
            barra.set(item['percentual'] / 100.0)

    def atualizar_membros_recentes(self):
        for widget in self.frame_membros.winfo_children():
            widget.destroy()

        registros = operacao.listar_gui(BANCO)
        ultimos = registros[-3:] if registros else []
        if not ultimos:
            ctk.CTkLabel(self.frame_membros, text='Nenhum membro cadastrado ainda.', text_color='#8E8A82').pack(anchor='w')
            return

        cores_av = [COR_CREME, COR_LIMAO, '#2A2A2A']
        cores_txt = [COR_TEXTO_PRETO, COR_TEXTO_PRETO, COR_CREME]
        for idx, reg in enumerate(ultimos):
            card_m = ctk.CTkFrame(self.frame_membros, fg_color='transparent')
            card_m.pack(side='left', expand=True)
            iniciais = ''.join([p[0].upper() for p in reg[1].split()[:2]])
            ctk.CTkButton(
                card_m, text=iniciais, width=42, height=42, corner_radius=21,
                fg_color=cores_av[idx % 3], hover_color=COR_LIMAO_HOVER,
                text_color=cores_txt[idx % 3], font=ctk.CTkFont(size=13, weight='bold'),
                command=lambda mat=str(reg[0]): self.carregar_registro_no_form(mat)
            ).pack()
            ctk.CTkLabel(card_m, text=reg[1].split()[0], font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(pady=(2, 0))

    def ao_selecionar_linha(self, event):
        selecionado = self.tabela.selection()
        if selecionado:
            self.carregar_registro_no_form(str(self.tabela.item(selecionado[0], 'values')[0]))

    def carregar_registro_no_form(self, matricula):
        reg = self.cache_registros.get(str(matricula))
        if not reg:
            return

        self.matricula_selecionada = str(reg[0])
        self.entry_nome.delete(0, 'end')
        self.entry_nome.insert(0, reg[1])
        self.entry_idade.delete(0, 'end')
        self.entry_idade.insert(0, reg[2])

        if reg[3] in self.mapa_cargos:
            self.combo_cargo.set(reg[3])
        self.lbl_salario_auto.configure(text=f'R$ {float(reg[5]):,.2f}')

        self.entry_cpf.configure(state='normal')
        self.entry_cpf.delete(0, 'end')
        self.entry_cpf.insert(0, reg[4])
        self.entry_cpf.configure(state='disabled')

        for widget, valor in (
            (self.entry_telefone, reg[6]),
            (self.entry_email, reg[7]),
            (self.entry_endereco, reg[8]),
            (self.entry_admissao, reg[9]),
        ):
            widget.delete(0, 'end')
            widget.insert(0, valor)

        self.combo_regime.set(reg[10])
        self.var_vt.set(str(reg[11]) == '1')

        self.lbl_titulo_form.configure(text='Editar Cadastro')
        self.lbl_badge_mat.configure(text=f'MAT #{self.matricula_selecionada}')
        self.btn_principal.configure(text='Salvar Alterações')
        self.btn_excluir.configure(state='normal')

    def limpar_formulario(self):
        self.matricula_selecionada = None
        self.entry_cpf.configure(state='normal')
        for campo in (
            self.entry_nome, self.entry_idade, self.entry_cpf,
            self.entry_telefone, self.entry_email, self.entry_endereco
        ):
            campo.delete(0, 'end')

        self.entry_admissao.delete(0, 'end')
        self.entry_admissao.insert(0, datetime.now().strftime('%d/%m/%Y'))
        self.var_vt.set(False)

        nomes = list(self.mapa_cargos.keys())
        if nomes:
            self.combo_cargo.set(nomes[0])
            self.ao_mudar_cargo(nomes[0])

        self.tabela.selection_remove(self.tabela.selection())
        self.lbl_titulo_form.configure(text='Novo Cadastro')
        self.lbl_badge_mat.configure(text='AUTO ID')
        self.btn_principal.configure(text='Cadastrar Funcionário')
        self.btn_excluir.configure(state='disabled')

    def preparar_novo_cadastro(self):
        self.limpar_formulario()
        self.entry_nome.focus()

    def focar_dashboard(self):
        self.entry_busca.delete(0, 'end')
        self.atualizar_tudo()

    def acao_salvar_ou_atualizar(self):
        dados = (
            self.entry_nome.get().strip(),
            self.entry_idade.get().strip(),
            self.combo_cargo.get().strip(),
        )
        extras = (
            self.entry_telefone.get().strip(),
            self.entry_email.get().strip(),
            self.entry_endereco.get().strip(),
            self.entry_admissao.get().strip(),
            self.combo_regime.get().strip(),
            self.var_vt.get(),
        )

        if self.matricula_selecionada is None:
            sucesso, msg = operacao.cadastro_gui(
                *dados, self.entry_cpf.get().strip(), *extras, BANCO
            )
        else:
            sucesso, msg = operacao.atualizar_gui(
                self.matricula_selecionada, *dados, *extras, BANCO
            )

        if sucesso:
            messagebox.showinfo('Sucesso', msg)
            self.limpar_formulario()
            self.atualizar_tudo()
        else:
            messagebox.showerror('Atenção', msg)

    def acao_excluir(self):
        if self.matricula_selecionada and messagebox.askyesno(
            'Confirmar Exclusão', f'Excluir matrícula {self.matricula_selecionada}?'
        ):
            sucesso, msg = operacao.excluir_gui(self.matricula_selecionada, BANCO)
            if sucesso:
                messagebox.showinfo('Sucesso', msg)
                self.limpar_formulario()
                self.atualizar_tudo()
            else:
                messagebox.showerror('Erro', msg)