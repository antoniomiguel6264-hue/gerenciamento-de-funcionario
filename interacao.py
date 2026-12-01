import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import operacao

# =====================================================================
# PALETA DE CORES 60 / 30 / 10 (PRETO DOMINANTE, CREME SECUNDÁRIO, LIMÃO)
# =====================================================================
COR_PRETO_BG = '#0B0B0B'        # 60% - Moldura externa e fundo geral
COR_PRETO_SHELL = '#121212'     # 60% - Container principal do Dashboard
COR_PRETO_CARD = '#1B1B1B'      # 60% - Superfícies escuras internas
COR_CREME = '#F5F0E6'           # 30% - Cards de apoio, Sidebar, Inputs e textos claros
COR_CREME_HOVER = '#E2DACB'     # 30% - Hover suave para elementos creme
COR_TEXTO_PRETO = '#121212'     # Texto escuro sobre creme e verde-limão
COR_LIMAO = '#AEEA00'           # 10% - Destaque principal (ações, seleção, gráficos)
COR_LIMAO_HOVER = '#94C900'     # 10% - Hover do verde-limão
COR_ALERTA = '#D32F2F'
COR_ALERTA_HOVER = '#9A0007'

ctk.set_appearance_mode('dark')

BANCO = 'empresa.db'
operacao.inicializar_arquivo(BANCO)


class AppFuncionarios(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title('Dashboard — Gestão de Funcionários')
        self.geometry('1180x700')
        self.minsize(1060, 640)
        self.configure(fg_color=COR_PRETO_BG)

        self.matricula_selecionada = None
        self.mapa_cargos = operacao.listar_cargos_gui(BANCO)
        self.cache_registros = {}

        # Container Principal Arredondado em PRETO (60% Dominante)
        self.shell = ctk.CTkFrame(
            self,
            fg_color=COR_PRETO_SHELL,
            corner_radius=22,
            border_width=1,
            border_color='#242424'
        )
        self.shell.pack(fill='both', expand=True, padx=16, pady=16)

        self.shell.grid_columnconfigure(0, weight=0)  # Sidebar fixa
        self.shell.grid_columnconfigure(1, weight=3)  # Área Central (Banner + Gráficos/Tabela)
        self.shell.grid_columnconfigure(2, weight=2)  # Painel Direito (Formulário + Membros)
        self.shell.grid_rowconfigure(0, weight=1)

        self._montar_sidebar()
        self._montar_coluna_central()
        self._montar_coluna_direita()

        self.atualizar_tudo()

    # =================================================================
    # 1. SIDEBAR ESQUERDA (EM CREME - 30% CONTRASTE SOBRE O PRETO)
    # =================================================================
    def _montar_sidebar(self):
        sidebar = ctk.CTkFrame(
            self.shell,
            width=76,
            fg_color=COR_CREME,
            corner_radius=18
        )
        sidebar.grid(row=0, column=0, sticky='ns', padx=(10, 8), pady=10)
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text='RH',
            font=ctk.CTkFont(size=20, weight='bold'),
            text_color=COR_TEXTO_PRETO
        ).pack(pady=(22, 30))

        self.btn_nav_dash = ctk.CTkButton(
            sidebar, text='⌂', width=54, height=44,
            fg_color=COR_LIMAO, hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO, font=ctk.CTkFont(size=20, weight='bold'),
            corner_radius=12, command=self.focar_dashboard
        )
        self.btn_nav_dash.pack(pady=8)

        self.btn_nav_novo = ctk.CTkButton(
            sidebar, text='+', width=54, height=44,
            fg_color=COR_PRETO_SHELL, hover_color='#2A2A2A',
            text_color=COR_CREME, font=ctk.CTkFont(size=22, weight='bold'),
            corner_radius=12, command=self.preparar_novo_cadastro
        )
        self.btn_nav_novo.pack(pady=8)

        # Botão para abrir o Gerenciador de Plano de Cargos e Salários
        self.btn_nav_cargos = ctk.CTkButton(
            sidebar, text='$', width=54, height=44,
            fg_color=COR_PRETO_SHELL, hover_color='#2A2A2A',
            text_color=COR_LIMAO, font=ctk.CTkFont(size=18, weight='bold'),
            corner_radius=12, command=self.abrir_gestao_cargos
        )
        self.btn_nav_cargos.pack(pady=8)

        ctk.CTkButton(
            sidebar, text='↻', width=54, height=44,
            fg_color='transparent', hover_color=COR_CREME_HOVER,
            text_color=COR_TEXTO_PRETO, font=ctk.CTkFont(size=20, weight='bold'),
            command=self.atualizar_tudo
        ).pack(side='bottom', pady=18)

    # =================================================================
    # 2. COLUNA CENTRAL (HEADER + BANNER HERO + CARDS INFERIORES)
    # =================================================================
    def _montar_coluna_central(self):
        centro = ctk.CTkFrame(self.shell, fg_color='transparent')
        centro.grid(row=0, column=1, sticky='nsew', padx=8, pady=12)
        centro.grid_rowconfigure(2, weight=1)
        centro.grid_columnconfigure(0, weight=1)

        # --- Top Bar ---
        topbar = ctk.CTkFrame(centro, fg_color='transparent')
        topbar.grid(row=0, column=0, sticky='ew', pady=(4, 12))

        ctk.CTkLabel(
            topbar,
            text='Dashboard de Pessoal',
            font=ctk.CTkFont(size=22, weight='bold'),
            text_color=COR_CREME
        ).pack(side='left')

        self.entry_busca = ctk.CTkEntry(
            topbar,
            width=260,
            height=36,
            placeholder_text='🔍 Pesquisar nome, matrícula ou CPF...',
            fg_color=COR_CREME,
            text_color=COR_TEXTO_PRETO,
            placeholder_text_color='#6E6A63',
            border_width=0,
            corner_radius=10
        )
        self.entry_busca.pack(side='right')
        self.entry_busca.bind('<KeyRelease>', lambda e: self.carregar_tabela())

        # --- Banner Hero ---
        banner = ctk.CTkFrame(
            centro,
            fg_color=COR_PRETO_CARD,
            corner_radius=18,
            height=155,
            border_width=1,
            border_color='#2C2C2C'
        )
        banner.grid(row=1, column=0, sticky='ew', pady=(0, 14))
        banner.grid_propagate(False)

        banner_esq = ctk.CTkFrame(banner, fg_color='transparent')
        banner_esq.pack(side='left', fill='both', expand=True, padx=22, pady=18)

        ctk.CTkLabel(
            banner_esq,
            text='Painel Administrativo,',
            font=ctk.CTkFont(size=20, weight='bold'),
            text_color=COR_CREME
        ).pack(anchor='w')

        ctk.CTkLabel(
            banner_esq,
            text='Plano de Cargos & Folha Salarial',
            font=ctk.CTkFont(size=15, weight='bold'),
            text_color=COR_LIMAO
        ).pack(anchor='w', pady=(0, 10))

        data_hoje = datetime.now().strftime('%d %B %Y').upper()
        ctk.CTkLabel(
            banner_esq,
            text=f'{data_hoje}   •   SQLITE ATIVO',
            font=ctk.CTkFont(size=11, weight='bold'),
            text_color='#A09B90'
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

        # --- Área Inferior Dividida em 2 Cards ---
        inferior = ctk.CTkFrame(centro, fg_color='transparent')
        inferior.grid(row=2, column=0, sticky='nsew')
        inferior.grid_columnconfigure(0, weight=2)
        inferior.grid_columnconfigure(1, weight=3)
        inferior.grid_rowconfigure(0, weight=1)

        # Card Esquerdo: Distribuição por Cargo
        card_consumo = ctk.CTkFrame(
            inferior,
            fg_color=COR_PRETO_CARD,
            corner_radius=16,
            border_width=1,
            border_color='#2C2C2C'
        )
        card_consumo.grid(row=0, column=0, sticky='nsew', padx=(0, 8))

        header_orc = ctk.CTkFrame(card_consumo, fg_color='transparent')
        header_orc.pack(fill='x', padx=16, pady=(14, 8))
        ctk.CTkLabel(
            header_orc, text='Folha por\nCargo', justify='left',
            font=ctk.CTkFont(size=15, weight='bold'), text_color=COR_CREME
        ).pack(side='left')
        ctk.CTkLabel(
            header_orc, text='⚡', font=ctk.CTkFont(size=18), text_color=COR_LIMAO
        ).pack(side='right')

        self.frame_barras = ctk.CTkFrame(card_consumo, fg_color='transparent')
        self.frame_barras.pack(fill='both', expand=True, padx=16, pady=4)

        pilula_total = ctk.CTkFrame(card_consumo, fg_color=COR_CREME, corner_radius=12)
        pilula_total.pack(fill='x', padx=14, pady=14)

        self.lbl_total_mensal = ctk.CTkLabel(
            pilula_total, text='R$ 0,00 / mês',
            font=ctk.CTkFont(size=15, weight='bold'), text_color=COR_TEXTO_PRETO
        )
        self.lbl_total_mensal.pack(pady=(8, 0))

        self.lbl_total_anual = ctk.CTkLabel(
            pilula_total, text='Projeção anual: R$ 0,00',
            font=ctk.CTkFont(size=10, weight='bold'), text_color='#4A4742'
        )
        self.lbl_total_anual.pack(pady=(0, 8))

        # Card Direito: Tabela Interativa
        card_tabela = ctk.CTkFrame(
            inferior,
            fg_color=COR_PRETO_CARD,
            corner_radius=16,
            border_width=1,
            border_color='#2C2C2C'
        )
        card_tabela.grid(row=0, column=1, sticky='nsew', padx=(8, 0))

        ctk.CTkLabel(
            card_tabela, text='Quadro de Colaboradores',
            font=ctk.CTkFont(size=14, weight='bold'), text_color=COR_LIMAO
        ).pack(anchor='w', padx=16, pady=(14, 6))

        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            'Treeview',
            background=COR_PRETO_CARD,
            foreground=COR_CREME,
            rowheight=28,
            fieldbackground=COR_PRETO_CARD,
            borderwidth=0,
            font=('Segoe UI', 9)
        )
        style.map(
            'Treeview',
            background=[('selected', COR_LIMAO)],
            foreground=[('selected', COR_TEXTO_PRETO)]
        )
        style.configure(
            'Treeview.Heading',
            background=COR_CREME,
            foreground=COR_TEXTO_PRETO,
            font=('Segoe UI', 9, 'bold'),
            relief='flat'
        )
        style.map('Treeview.Heading', background=[('active', COR_CREME_HOVER)])

        colunas = ('Mat.', 'Nome', 'Cargo', 'Salário')
        self.tabela = ttk.Treeview(card_tabela, columns=colunas, show='headings')

        larguras = {'Mat.': 52, 'Nome': 135, 'Cargo': 115, 'Salário': 85}
        for col in colunas:
            self.tabela.heading(col, text=col)
            self.tabela.column(col, width=larguras[col], anchor='center')

        self.tabela.pack(fill='both', expand=True, padx=10, pady=(0, 12))
        self.tabela.bind('<<TreeviewSelect>>', self.ao_selecionar_linha)

    # =================================================================
    # 3. COLUNA DIREITA (FORMULÁRIO COM CARGO DEFINIDO + MEMBROS)
    # =================================================================
    def _montar_coluna_direita(self):
        direita = ctk.CTkFrame(self.shell, fg_color='transparent')
        direita.grid(row=0, column=2, sticky='nsew', padx=(8, 14), pady=12)

        header_dir = ctk.CTkFrame(direita, fg_color='transparent')
        header_dir.pack(fill='x', pady=(4, 10))

        self.lbl_titulo_form = ctk.CTkLabel(
            header_dir,
            text='Novo Cadastro',
            font=ctk.CTkFont(size=18, weight='bold'),
            text_color=COR_CREME
        )
        self.lbl_titulo_form.pack(side='left')

        self.lbl_badge_mat = ctk.CTkLabel(
            header_dir,
            text='AUTO ID',
            font=ctk.CTkFont(size=11, weight='bold'),
            fg_color=COR_LIMAO,
            text_color=COR_TEXTO_PRETO,
            corner_radius=8,
            padx=8, pady=2
        )
        self.lbl_badge_mat.pack(side='right')

        estilo_campo_card = {
            'fg_color': COR_PRETO_CARD,
            'corner_radius': 12,
            'border_width': 1,
            'border_color': '#2C2C2C'
        }
        estilo_input = {
            'fg_color': COR_CREME,
            'text_color': COR_TEXTO_PRETO,
            'placeholder_text_color': '#6E6A63',
            'border_width': 0,
            'height': 32
        }

        # Card Campo 1: Nome
        c_nome = ctk.CTkFrame(direita, **estilo_campo_card)
        c_nome.pack(fill='x', pady=4)
        ctk.CTkLabel(
            c_nome, text='Nome Completo', font=ctk.CTkFont(size=11, weight='bold'),
            text_color=COR_CREME
        ).pack(anchor='w', padx=12, pady=(6, 0))
        self.entry_nome = ctk.CTkEntry(c_nome, placeholder_text='Ex: Ana Silva', **estilo_input)
        self.entry_nome.pack(fill='x', padx=10, pady=(2, 8))

        # Card Campo 2: Cargo (Dropdown vinculado ao Plano de Cargos)
        c_cargo = ctk.CTkFrame(direita, **estilo_campo_card)
        c_cargo.pack(fill='x', pady=4)

        topo_cargo = ctk.CTkFrame(c_cargo, fg_color='transparent')
        topo_cargo.pack(fill='x', padx=12, pady=(6, 0))
        ctk.CTkLabel(
            topo_cargo, text='Cargo (Tabela Salarial)', font=ctk.CTkFont(size=11, weight='bold'),
            text_color=COR_CREME
        ).pack(side='left')

        ctk.CTkButton(
            topo_cargo, text='+ Editar Pisos', width=82, height=20,
            fg_color='transparent', hover_color='#2C2C2C',
            text_color=COR_LIMAO, font=ctk.CTkFont(size=10, weight='bold'),
            command=self.abrir_gestao_cargos
        ).pack(side='right')

        lista_nomes_cargos = list(self.mapa_cargos.keys()) or ['Sem cargos']
        self.combo_cargo = ctk.CTkOptionMenu(
            c_cargo,
            values=lista_nomes_cargos,
            fg_color=COR_CREME,
            button_color=COR_LIMAO,
            button_hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO,
            dropdown_fg_color=COR_PRETO_CARD,
            dropdown_text_color=COR_CREME,
            dropdown_hover_color='#2E2E2E',
            height=32,
            command=self.ao_mudar_cargo
        )
        self.combo_cargo.pack(fill='x', padx=10, pady=(2, 8))

        # Card Campo 3: Idade e Salário Automático lado a lado
        c_duplo = ctk.CTkFrame(direita, fg_color='transparent')
        c_duplo.pack(fill='x', pady=4)
        c_duplo.grid_columnconfigure(0, weight=1)
        c_duplo.grid_columnconfigure(1, weight=2)

        c_idade = ctk.CTkFrame(c_duplo, **estilo_campo_card)
        c_idade.grid(row=0, column=0, sticky='ew', padx=(0, 4))
        ctk.CTkLabel(
            c_idade, text='Idade', font=ctk.CTkFont(size=11, weight='bold'),
            text_color=COR_CREME
        ).pack(anchor='w', padx=10, pady=(6, 0))
        self.entry_idade = ctk.CTkEntry(c_idade, placeholder_text='28', **estilo_input)
        self.entry_idade.pack(fill='x', padx=8, pady=(2, 8))

        c_sal = ctk.CTkFrame(c_duplo, **estilo_campo_card)
        c_sal.grid(row=0, column=1, sticky='ew', padx=(4, 0))
        ctk.CTkLabel(
            c_sal, text='Piso Salarial (Auto)', font=ctk.CTkFont(size=11, weight='bold'),
            text_color=COR_LIMAO
        ).pack(anchor='w', padx=10, pady=(6, 0))

        self.lbl_salario_auto = ctk.CTkLabel(
            c_sal,
            text='R$ 0,00',
            height=32,
            fg_color='#252525',
            text_color=COR_LIMAO,
            font=ctk.CTkFont(size=13, weight='bold'),
            corner_radius=6
        )
        self.lbl_salario_auto.pack(fill='x', padx=8, pady=(2, 8))

        # Card Campo 4: CPF
        c_cpf = ctk.CTkFrame(direita, **estilo_campo_card)
        c_cpf.pack(fill='x', pady=4)
        ctk.CTkLabel(
            c_cpf, text='CPF (11 dígitos)', font=ctk.CTkFont(size=11, weight='bold'),
            text_color=COR_CREME
        ).pack(anchor='w', padx=12, pady=(6, 0))
        self.entry_cpf = ctk.CTkEntry(c_cpf, placeholder_text='Somente números', **estilo_input)
        self.entry_cpf.pack(fill='x', padx=10, pady=(2, 8))

        # Botões de Ação
        frame_btns = ctk.CTkFrame(direita, fg_color='transparent')
        frame_btns.pack(fill='x', pady=(10, 6))

        self.btn_principal = ctk.CTkButton(
            frame_btns,
            text='Cadastrar Funcionário',
            height=38,
            fg_color=COR_LIMAO,
            hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO,
            font=ctk.CTkFont(size=13, weight='bold'),
            corner_radius=10,
            command=self.acao_salvar_ou_atualizar
        )
        self.btn_principal.pack(fill='x', pady=(0, 6))

        sub_btns = ctk.CTkFrame(frame_btns, fg_color='transparent')
        sub_btns.pack(fill='x')

        self.btn_excluir = ctk.CTkButton(
            sub_btns,
            text='Excluir',
            height=32,
            fg_color=COR_ALERTA,
            hover_color=COR_ALERTA_HOVER,
            text_color=COR_CREME,
            font=ctk.CTkFont(size=12, weight='bold'),
            corner_radius=10,
            state='disabled',
            command=self.acao_excluir
        )
        self.btn_excluir.pack(side='left', fill='x', expand=True, padx=(0, 4))

        self.btn_limpar = ctk.CTkButton(
            sub_btns,
            text='Limpar',
            height=32,
            fg_color=COR_CREME,
            hover_color=COR_CREME_HOVER,
            text_color=COR_TEXTO_PRETO,
            font=ctk.CTkFont(size=12, weight='bold'),
            corner_radius=10,
            command=self.limpar_formulario
        )
        self.btn_limpar.pack(side='right', fill='x', expand=True, padx=(4, 0))

        # --- Seção Inferior: Membros Recentes ---
        ctk.CTkLabel(
            direita,
            text='Membros Recentes',
            font=ctk.CTkFont(size=16, weight='bold'),
            text_color=COR_CREME
        ).pack(anchor='w', pady=(12, 6))

        self.frame_membros = ctk.CTkFrame(direita, fg_color='transparent')
        self.frame_membros.pack(fill='x')

        # Inicializa o salário exibido conforme o primeiro cargo da lista
        if lista_nomes_cargos:
            self.ao_mudar_cargo(self.combo_cargo.get())

    # =================================================================
    # JANELA MODAL: GESTÃO DE CARGOS E PISOS SALARIAIS (BOTÃO $)
    # =================================================================
    def abrir_gestao_cargos(self):
        modal = ctk.CTkToplevel(self)
        modal.title('Plano de Cargos e Salários')
        modal.geometry('440x480')
        modal.configure(fg_color=COR_PRETO_SHELL)
        modal.transient(self)
        modal.grab_set()

        ctk.CTkLabel(
            modal, text='PLANO DE CARGOS E SALÁRIOS',
            font=ctk.CTkFont(size=16, weight='bold'), text_color=COR_LIMAO
        ).pack(pady=(16, 4))

        ctk.CTkLabel(
            modal, text='Ao editar um piso, todos os funcionários do cargo são atualizados.',
            font=ctk.CTkFont(size=11), text_color=COR_CREME
        ).pack(pady=(0, 12))

        card_novo = ctk.CTkFrame(modal, fg_color=COR_PRETO_CARD, corner_radius=12)
        card_novo.pack(fill='x', padx=18, pady=6)

        entry_novo_cargo = ctk.CTkEntry(
            card_novo, placeholder_text='Nome do Cargo (ex: Tech Lead)',
            fg_color=COR_CREME, text_color=COR_TEXTO_PRETO, border_width=0
        )
        entry_novo_cargo.pack(fill='x', padx=12, pady=(12, 6))

        entry_novo_piso = ctk.CTkEntry(
            card_novo, placeholder_text='Salário Base R$ (ex: 13500.00)',
            fg_color=COR_CREME, text_color=COR_TEXTO_PRETO, border_width=0
        )
        entry_novo_piso.pack(fill='x', padx=12, pady=6)

        caixa_lista = ctk.CTkTextbox(
            modal, fg_color=COR_PRETO_CARD, text_color=COR_CREME,
            font=ctk.CTkFont(family='Consolas', size=12)
        )
        caixa_lista.pack(fill='both', expand=True, padx=18, pady=12)

        def renderizar_lista_cargos():
            self.mapa_cargos = operacao.listar_cargos_gui(BANCO)
            caixa_lista.configure(state='normal')
            caixa_lista.delete('1.0', 'end')
            for cargo, sal in self.mapa_cargos.items():
                caixa_lista.insert('end', f'{cargo:<26} | R$ {sal:>10,.2f}\n')
            caixa_lista.configure(state='disabled')

            # Atualiza o menu suspenso da tela principal
            nomes = list(self.mapa_cargos.keys())
            if nomes:
                self.combo_cargo.configure(values=nomes)
                if self.combo_cargo.get() not in nomes:
                    self.combo_cargo.set(nomes[0])
                self.ao_mudar_cargo(self.combo_cargo.get())

        def salvar_piso():
            sucesso, msg = operacao.salvar_cargo_gui(
                entry_novo_cargo.get(), entry_novo_piso.get(), BANCO
            )
            if sucesso:
                entry_novo_cargo.delete(0, 'end')
                entry_novo_piso.delete(0, 'end')
                renderizar_lista_cargos()
                self.atualizar_tudo()
                messagebox.showinfo('Sucesso', msg, parent=modal)
            else:
                messagebox.showerror('Erro', msg, parent=modal)

        ctk.CTkButton(
            card_novo, text='Salvar / Atualizar Piso',
            fg_color=COR_LIMAO, hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO, font=ctk.CTkFont(weight='bold'),
            command=salvar_piso
        ).pack(fill='x', padx=12, pady=(6, 12))

        renderizar_lista_cargos()

    # =================================================================
    # MÉTODOS DE ATUALIZAÇÃO VISUAL E CONEXÃO COM operacao.py
    # =================================================================
    def ao_mudar_cargo(self, cargo_escolhido):
        salario = self.mapa_cargos.get(cargo_escolhido, 0.0)
        self.lbl_salario_auto.configure(text=f'R$ {salario:,.2f}')

    def atualizar_tudo(self):
        self.mapa_cargos = operacao.listar_cargos_gui(BANCO)
        self.carregar_tabela()
        self.atualizar_orcamento()
        self.atualizar_membros_recentes()

    def carregar_tabela(self):
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        termo = self.entry_busca.get()
        registros = operacao.consultar_gui(termo, BANCO)

        self.cache_registros = {}
        for reg in registros:
            self.cache_registros[str(reg[0])] = reg
            salario_fmt = f'R$ {float(reg[5]):,.2f}'
            self.tabela.insert('', 'end', values=(reg[0], reg[1], reg[3], salario_fmt))

    def atualizar_orcamento(self):
        dados = operacao.orcamento_gui(BANCO)

        self.lbl_banner_qtd.configure(text=str(dados['total_funcionarios']))
        self.lbl_banner_cargos.configure(text=str(len(dados['por_cargo'])))
        self.lbl_total_mensal.configure(text=f"R$ {dados['total_mensal']:,.2f} / mês")
        self.lbl_total_anual.configure(text=f"Projeção anual: R$ {dados['total_anual']:,.2f}")

        for widget in self.frame_barras.winfo_children():
            widget.destroy()

        if not dados['por_cargo']:
            ctk.CTkLabel(
                self.frame_barras, text='Sem dados cadastrados.',
                text_color='#8E8A82', font=ctk.CTkFont(size=12)
            ).pack(pady=20)
            return

        for item in dados['por_cargo'][:4]:
            linha = ctk.CTkFrame(self.frame_barras, fg_color='transparent')
            linha.pack(fill='x', pady=4)

            topo = ctk.CTkFrame(linha, fg_color='transparent')
            topo.pack(fill='x')
            ctk.CTkLabel(
                topo, text=item['cargo'][:16],
                font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME
            ).pack(side='left')
            ctk.CTkLabel(
                topo, text=f"{item['percentual']:.0f}%",
                font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_LIMAO
            ).pack(side='right')

            barra = ctk.CTkProgressBar(
                linha, height=8, fg_color='#2B2B2B', progress_color=COR_LIMAO, corner_radius=4
            )
            barra.pack(fill='x', pady=(2, 0))
            barra.set(item['percentual'] / 100.0)

    def atualizar_membros_recentes(self):
        for widget in self.frame_membros.winfo_children():
            widget.destroy()

        registros = operacao.listar_gui(BANCO)
        ultimos = registros[-3:] if registros else []

        if not ultimos:
            ctk.CTkLabel(
                self.frame_membros, text='Nenhum membro cadastrado ainda.',
                text_color='#8E8A82', font=ctk.CTkFont(size=12)
            ).pack(anchor='w')
            return

        cores_avatar = [COR_CREME, COR_LIMAO, '#2A2A2A']
        cores_texto = [COR_TEXTO_PRETO, COR_TEXTO_PRETO, COR_CREME]

        for idx, reg in enumerate(ultimos):
            card_m = ctk.CTkFrame(self.frame_membros, fg_color='transparent')
            card_m.pack(side='left', expand=True)

            iniciais = ''.join([p[0].upper() for p in reg[1].split()[:2]])
            btn_av = ctk.CTkButton(
                card_m,
                text=iniciais,
                width=48,
                height=48,
                corner_radius=24,
                fg_color=cores_avatar[idx % 3],
                hover_color=COR_LIMAO_HOVER,
                text_color=cores_texto[idx % 3],
                font=ctk.CTkFont(size=14, weight='bold'),
                command=lambda mat=str(reg[0]): self.carregar_registro_no_form(mat)
            )
            btn_av.pack()

            primeiro_nome = reg[1].split()[0]
            ctk.CTkLabel(
                card_m, text=primeiro_nome,
                font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME
            ).pack(pady=(3, 0))

    # =================================================================
    # INTERAÇÃO DO FORMULÁRIO (CADASTRAR / EDITAR / EXCLUIR)
    # =================================================================
    def ao_selecionar_linha(self, event):
        selecionado = self.tabela.selection()
        if not selecionado:
            return
        mat = str(self.tabela.item(selecionado[0], 'values')[0])
        self.carregar_registro_no_form(mat)

    def carregar_registro_no_form(self, matricula):
        reg = self.cache_registros.get(str(matricula))
        if not reg:
            return

        self.matricula_selecionada = str(reg[0])

        self.entry_nome.delete(0, 'end')
        self.entry_nome.insert(0, reg[1])

        self.entry_idade.delete(0, 'end')
        self.entry_idade.insert(0, reg[2])

        cargo_atual = reg[3]
        if cargo_atual in self.mapa_cargos:
            self.combo_cargo.set(cargo_atual)
        self.lbl_salario_auto.configure(text=f'R$ {float(reg[5]):,.2f}')

        self.entry_cpf.configure(state='normal')
        self.entry_cpf.delete(0, 'end')
        self.entry_cpf.insert(0, reg[4])
        self.entry_cpf.configure(state='disabled')

        self.lbl_titulo_form.configure(text='Editar Cadastro')
        self.lbl_badge_mat.configure(text=f'MAT #{self.matricula_selecionada}')
        self.btn_principal.configure(text='Salvar Alterações')
        self.btn_excluir.configure(state='normal')

    def limpar_formulario(self):
        self.matricula_selecionada = None
        self.entry_cpf.configure(state='normal')

        for campo in (self.entry_nome, self.entry_idade, self.entry_cpf):
            campo.delete(0, 'end')

        nomes_cargos = list(self.mapa_cargos.keys())
        if nomes_cargos:
            self.combo_cargo.set(nomes_cargos[0])
            self.ao_mudar_cargo(nomes_cargos[0])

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
        nome = self.entry_nome.get().strip()
        idade = self.entry_idade.get().strip()
        cargo = self.combo_cargo.get().strip()

        if self.matricula_selecionada is None:
            cpf = self.entry_cpf.get().strip()
            sucesso, msg = operacao.cadastro_gui(nome, idade, cargo, cpf, BANCO)
        else:
            sucesso, msg = operacao.atualizar_gui(
                self.matricula_selecionada, nome, idade, cargo, BANCO
            )

        if sucesso:
            messagebox.showinfo('Sucesso', msg)
            self.limpar_formulario()
            self.atualizar_tudo()
        else:
            messagebox.showerror('Atenção', msg)

    def acao_excluir(self):
        if not self.matricula_selecionada:
            return

        if messagebox.askyesno('Confirmar Exclusão', f'Excluir matrícula {self.matricula_selecionada}?'):
            sucesso, msg = operacao.excluir_gui(self.matricula_selecionada, BANCO)
            if sucesso:
                messagebox.showinfo('Sucesso', msg)
                self.limpar_formulario()
                self.atualizar_tudo()
            else:
                messagebox.showerror('Erro', msg)


if __name__ == '__main__':
    app = AppFuncionarios()
    app.mainloop()