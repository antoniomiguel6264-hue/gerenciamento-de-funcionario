import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import operacao_clientes as op_cli
from tema import (
    COR_PRETO_CARD, COR_CREME, COR_CREME_HOVER, COR_TEXTO_PRETO,
    COR_LIMAO, COR_LIMAO_HOVER, COR_ALERTA, COR_ALERTA_HOVER,
    ESTILO_CARD, ESTILO_INPUT
)


class PainelClientes(ctk.CTkFrame):
    """Painel Bento Grid (Coluna Central + Coluna Direita) para Gestão de Clientes."""

    def __init__(self, master, banco='empresa.db'):
        super().__init__(master, fg_color='transparent')
        self.banco = banco
        self.cliente_selecionado_id = None
        self.cache_clientes = {}

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self._montar_coluna_central()
        self._montar_coluna_direita()
        self.atualizar_tudo()

    # =================================================================
    # COLUNA CENTRAL (TOPBAR + BANNER + DISTRIBUIÇÃO + TABELA)
    # =================================================================
    def _montar_coluna_central(self):
        centro = ctk.CTkFrame(self, fg_color='transparent')
        centro.grid(row=0, column=0, sticky='nsew', padx=8, pady=12)
        centro.grid_rowconfigure(2, weight=1)
        centro.grid_columnconfigure(0, weight=1)

        # Top Bar
        topbar = ctk.CTkFrame(centro, fg_color='transparent')
        topbar.grid(row=0, column=0, sticky='ew', pady=(4, 12))

        ctk.CTkLabel(
            topbar, text='Carteira de Clientes',
            font=ctk.CTkFont(size=22, weight='bold'), text_color=COR_CREME
        ).pack(side='left')

        self.entry_busca = ctk.CTkEntry(
            topbar, width=290,
            placeholder_text='🔍 Nome, Razão Social, CPF/CNPJ ou tel...',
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
            banner_esq, text='Relacionamento Comercial,',
            font=ctk.CTkFont(size=20, weight='bold'), text_color=COR_CREME
        ).pack(anchor='w')

        ctk.CTkLabel(
            banner_esq, text='Base de Clientes PF & PJ',
            font=ctk.CTkFont(size=15, weight='bold'), text_color=COR_LIMAO
        ).pack(anchor='w', pady=(0, 10))

        ctk.CTkLabel(
            banner_esq,
            text=f"{datetime.now().strftime('%d %B %Y').upper()}   •   CÓDIGOS A PARTIR DE #5001",
            font=ctk.CTkFont(size=10, weight='bold'), text_color='#A09B90'
        ).pack(anchor='w')

        banner_dir = ctk.CTkFrame(banner, fg_color=COR_CREME, corner_radius=14)
        banner_dir.pack(side='right', padx=20, pady=20)

        col_m1 = ctk.CTkFrame(banner_dir, fg_color='transparent')
        col_m1.pack(side='left', padx=18, pady=12)
        self.lbl_banner_total = ctk.CTkLabel(
            col_m1, text='0', font=ctk.CTkFont(size=24, weight='bold'), text_color=COR_TEXTO_PRETO
        )
        self.lbl_banner_total.pack()
        ctk.CTkLabel(col_m1, text='clientes', font=ctk.CTkFont(size=11, weight='bold'), text_color='#4A4742').pack()

        ctk.CTkFrame(banner_dir, width=1, height=40, fg_color='#CFC7B8').pack(side='left')

        col_m2 = ctk.CTkFrame(banner_dir, fg_color='transparent')
        col_m2.pack(side='left', padx=18, pady=12)
        self.lbl_banner_ativos = ctk.CTkLabel(
            col_m2, text='0', font=ctk.CTkFont(size=24, weight='bold'), text_color=COR_TEXTO_PRETO
        )
        self.lbl_banner_ativos.pack()
        ctk.CTkLabel(col_m2, text='ativos', font=ctk.CTkFont(size=11, weight='bold'), text_color='#4A4742').pack()

        # Área Inferior (Gráfico de Perfil + Tabela)
        inferior = ctk.CTkFrame(centro, fg_color='transparent')
        inferior.grid(row=2, column=0, sticky='nsew')
        inferior.grid_columnconfigure(0, weight=2)
        inferior.grid_columnconfigure(1, weight=3)
        inferior.grid_rowconfigure(0, weight=1)

        # Card Esquerdo: Perfil da Carteira
        card_perfil = ctk.CTkFrame(inferior, **ESTILO_CARD)
        card_perfil.configure(corner_radius=16)
        card_perfil.grid(row=0, column=0, sticky='nsew', padx=(0, 8))

        header_perf = ctk.CTkFrame(card_perfil, fg_color='transparent')
        header_perf.pack(fill='x', padx=16, pady=(14, 8))
        ctk.CTkLabel(
            header_perf, text='Perfil da\nCarteira', justify='left',
            font=ctk.CTkFont(size=15, weight='bold'), text_color=COR_CREME
        ).pack(side='left')
        ctk.CTkLabel(header_perf, text='◈', font=ctk.CTkFont(size=18), text_color=COR_LIMAO).pack(side='right')

        self.frame_barras = ctk.CTkFrame(card_perfil, fg_color='transparent')
        self.frame_barras.pack(fill='both', expand=True, padx=16, pady=4)

        pilula_resumo = ctk.CTkFrame(card_perfil, fg_color=COR_CREME, corner_radius=12)
        pilula_resumo.pack(fill='x', padx=14, pady=14)
        self.lbl_resumo_pf_pj = ctk.CTkLabel(
            pilula_resumo, text='PF: 0   •   PJ: 0',
            font=ctk.CTkFont(size=14, weight='bold'), text_color=COR_TEXTO_PRETO
        )
        self.lbl_resumo_pf_pj.pack(pady=(8, 0))
        self.lbl_resumo_leads = ctk.CTkLabel(
            pilula_resumo, text='Em negociação (Leads): 0',
            font=ctk.CTkFont(size=11, weight='bold'), text_color='#2E5A00'
        )
        self.lbl_resumo_leads.pack(pady=(1, 8))

        # Card Direito: Tabela de Clientes
        card_tabela = ctk.CTkFrame(inferior, **ESTILO_CARD)
        card_tabela.configure(corner_radius=16)
        card_tabela.grid(row=0, column=1, sticky='nsew', padx=(8, 0))

        ctk.CTkLabel(
            card_tabela, text='Clientes Cadastrados',
            font=ctk.CTkFont(size=14, weight='bold'), text_color=COR_LIMAO
        ).pack(anchor='w', padx=16, pady=(14, 6))

        colunas = ('ID', 'Nome / Razão Social', 'Tipo', 'Telefone', 'Status')
        self.tabela = ttk.Treeview(card_tabela, columns=colunas, show='headings')
        larguras = {'ID': 52, 'Nome / Razão Social': 145, 'Tipo': 48, 'Telefone': 98, 'Status': 74}
        for col in colunas:
            self.tabela.heading(col, text=col)
            self.tabela.column(col, width=larguras[col], anchor='center')

        self.tabela.pack(fill='both', expand=True, padx=10, pady=(0, 12))
        self.tabela.bind('<<TreeviewSelect>>', self.ao_selecionar_linha)

    # =================================================================
    # COLUNA DIREITA (FORMULÁRIO PF/PJ + CLIENTES RECENTES)
    # =================================================================
    def _criar_campo(self, parent, rotulo, placeholder):
        card = ctk.CTkFrame(parent, **ESTILO_CARD)
        card.pack(fill='x', pady=3)
        lbl = ctk.CTkLabel(
            card, text=rotulo, font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME
        )
        lbl.pack(anchor='w', padx=12, pady=(5, 0))
        entry = ctk.CTkEntry(card, placeholder_text=placeholder, **ESTILO_INPUT)
        entry.pack(fill='x', padx=10, pady=(2, 7))
        return entry, lbl

    def _montar_coluna_direita(self):
        direita = ctk.CTkFrame(self, fg_color='transparent')
        direita.grid(row=0, column=1, sticky='nsew', padx=(8, 14), pady=12)
        direita.grid_rowconfigure(1, weight=1)
        direita.grid_columnconfigure(0, weight=1)

        header_dir = ctk.CTkFrame(direita, fg_color='transparent')
        header_dir.grid(row=0, column=0, sticky='ew', pady=(4, 6))
        self.lbl_titulo_form = ctk.CTkLabel(
            header_dir, text='Novo Cliente', font=ctk.CTkFont(size=18, weight='bold'), text_color=COR_CREME
        )
        self.lbl_titulo_form.pack(side='left')
        self.lbl_badge_id = ctk.CTkLabel(
            header_dir, text='AUTO ID', font=ctk.CTkFont(size=11, weight='bold'),
            fg_color=COR_LIMAO, text_color=COR_TEXTO_PRETO, corner_radius=8, padx=8, pady=2
        )
        self.lbl_badge_id.pack(side='right')

        scroll = ctk.CTkScrollableFrame(
            direita, fg_color='transparent',
            scrollbar_button_color='#2C2C2C', scrollbar_button_hover_color=COR_LIMAO
        )
        scroll.grid(row=1, column=0, sticky='nsew')

        # Tipo de Pessoa (PF / PJ) e Status lado a lado
        c_duplo = ctk.CTkFrame(scroll, fg_color='transparent')
        c_duplo.pack(fill='x', pady=3)
        c_duplo.grid_columnconfigure(0, weight=1)
        c_duplo.grid_columnconfigure(1, weight=1)

        c_tipo = ctk.CTkFrame(c_duplo, **ESTILO_CARD)
        c_tipo.grid(row=0, column=0, sticky='ew', padx=(0, 3))
        ctk.CTkLabel(c_tipo, text='Tipo de Pessoa', font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(anchor='w', padx=10, pady=(5, 0))
        self.combo_tipo = ctk.CTkOptionMenu(
            c_tipo, values=['PF', 'PJ'], fg_color=COR_CREME,
            button_color=COR_LIMAO, button_hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO, height=30, command=self.ao_mudar_tipo_pessoa
        )
        self.combo_tipo.pack(fill='x', padx=8, pady=(2, 7))

        c_status = ctk.CTkFrame(c_duplo, **ESTILO_CARD)
        c_status.grid(row=0, column=1, sticky='ew', padx=(3, 0))
        ctk.CTkLabel(c_status, text='Status', font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(anchor='w', padx=10, pady=(5, 0))
        self.combo_status = ctk.CTkOptionMenu(
            c_status, values=['Ativo', 'Potencial', 'Inativo'], fg_color=COR_CREME,
            button_color=COR_LIMAO, button_hover_color=COR_LIMAO_HOVER,
            text_color=COR_TEXTO_PRETO, height=30
        )
        self.combo_status.pack(fill='x', padx=8, pady=(2, 7))

        self.entry_nome, self.lbl_nome = self._criar_campo(scroll, 'Nome Completo', 'Ex: Carlos Andrade')
        self.entry_doc, self.lbl_doc = self._criar_campo(scroll, 'CPF (11 dígitos)', 'Somente números')
        self.entry_tel, _ = self._criar_campo(scroll, 'Telefone / WhatsApp', '(87) 99999-0000')
        self.entry_email, _ = self._criar_campo(scroll, 'E-mail de Contato', 'contato@cliente.com')
        self.entry_end, _ = self._criar_campo(scroll, 'Endereço / Sede', 'Rua, Nº, Bairro - Cidade/UF')

        # Rodapé fixo
        rodape = ctk.CTkFrame(direita, fg_color='transparent')
        rodape.grid(row=2, column=0, sticky='ew', pady=(8, 0))

        self.btn_principal = ctk.CTkButton(
            rodape, text='Cadastrar Cliente', height=36, fg_color=COR_LIMAO,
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
            rodape, text='Clientes Recentes', font=ctk.CTkFont(size=14, weight='bold'), text_color=COR_CREME
        ).pack(anchor='w', pady=(10, 4))

        self.frame_recentes = ctk.CTkFrame(rodape, fg_color='transparent')
        self.frame_recentes.pack(fill='x')

    # =================================================================
    # INTERAÇÕES E ATUALIZAÇÃO DE DADOS
    # =================================================================
    def ao_mudar_tipo_pessoa(self, tipo):
        if tipo == 'PJ':
            self.lbl_nome.configure(text='Razão Social / Nome Fantasia')
            self.entry_nome.configure(placeholder_text='Ex: Tech Sertão Ltda')
            self.lbl_doc.configure(text='CNPJ (14 dígitos)')
            self.entry_doc.configure(placeholder_text='Somente números (14 dígitos)')
        else:
            self.lbl_nome.configure(text='Nome Completo')
            self.entry_nome.configure(placeholder_text='Ex: Carlos Andrade')
            self.lbl_doc.configure(text='CPF (11 dígitos)')
            self.entry_doc.configure(placeholder_text='Somente números (11 dígitos)')

    def atualizar_tudo(self):
        self.carregar_tabela()
        self.atualizar_estatisticas()
        self.atualizar_recentes()

    def carregar_tabela(self):
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        registros = op_cli.consultar_clientes_gui(self.entry_busca.get(), self.banco)
        self.cache_clientes = {}
        for reg in registros:
            # reg = [0:id, 1:nome_razao, 2:tipo, 3:doc, 4:tel, 5:email, 6:end, 7:status, 8:data]
            self.cache_clientes[str(reg[0])] = reg
            self.tabela.insert('', 'end', values=(reg[0], reg[1], reg[2], reg[4], reg[7]))

    def atualizar_estatisticas(self):
        stats = op_cli.estatisticas_clientes_gui(self.banco)
        self.lbl_banner_total.configure(text=str(stats['total']))
        self.lbl_banner_ativos.configure(text=str(stats['ativos']))
        self.lbl_resumo_pf_pj.configure(text=f"PF: {stats['pf']}   •   PJ: {stats['pj']}")
        self.lbl_resumo_leads.configure(text=f"Em negociação (Leads): {stats['potenciais']}")

        for widget in self.frame_barras.winfo_children():
            widget.destroy()

        if not stats['distribuicao']:
            ctk.CTkLabel(self.frame_barras, text='Nenhum cliente cadastrado.', text_color='#8E8A82').pack(pady=20)
            return

        for item in stats['distribuicao']:
            linha = ctk.CTkFrame(self.frame_barras, fg_color='transparent')
            linha.pack(fill='x', pady=4)
            topo = ctk.CTkFrame(linha, fg_color='transparent')
            topo.pack(fill='x')
            ctk.CTkLabel(topo, text=item['categoria'][:20], font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(side='left')
            ctk.CTkLabel(topo, text=f"{item['quantidade']} ({item['percentual']:.0f}%)", font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_LIMAO).pack(side='right')
            barra = ctk.CTkProgressBar(linha, height=8, fg_color='#2B2B2B', progress_color=COR_LIMAO, corner_radius=4)
            barra.pack(fill='x', pady=(2, 0))
            barra.set(item['percentual'] / 100.0)

    def atualizar_recentes(self):
        for widget in self.frame_recentes.winfo_children():
            widget.destroy()

        registros = op_cli.listar_clientes_gui(self.banco)
        ultimos = registros[:3] if registros else []
        if not ultimos:
            ctk.CTkLabel(self.frame_recentes, text='Nenhum cliente recente.', text_color='#8E8A82').pack(anchor='w')
            return

        cores_av = [COR_CREME, COR_LIMAO, '#2A2A2A']
        cores_txt = [COR_TEXTO_PRETO, COR_TEXTO_PRETO, COR_CREME]
        for idx, reg in enumerate(ultimos):
            card_c = ctk.CTkFrame(self.frame_recentes, fg_color='transparent')
            card_c.pack(side='left', expand=True)
            iniciais = ''.join([p[0].upper() for p in reg[1].split()[:2]])
            ctk.CTkButton(
                card_c, text=iniciais, width=42, height=42, corner_radius=21,
                fg_color=cores_av[idx % 3], hover_color=COR_LIMAO_HOVER,
                text_color=cores_txt[idx % 3], font=ctk.CTkFont(size=13, weight='bold'),
                command=lambda cid=str(reg[0]): self.carregar_no_form(cid)
            ).pack()
            ctk.CTkLabel(card_c, text=reg[1].split()[0], font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME).pack(pady=(2, 0))

    def ao_selecionar_linha(self, event):
        selecionado = self.tabela.selection()
        if selecionado:
            self.carregar_no_form(str(self.tabela.item(selecionado[0], 'values')[0]))

    def carregar_no_form(self, cliente_id):
        reg = self.cache_clientes.get(str(cliente_id))
        if not reg:
            return

        self.cliente_selecionado_id = str(reg[0])
        self.combo_tipo.set(reg[2])
        self.ao_mudar_tipo_pessoa(reg[2])
        self.combo_status.set(reg[7])

        for widget, valor in (
            (self.entry_nome, reg[1]),
            (self.entry_doc, reg[3]),
            (self.entry_tel, reg[4]),
            (self.entry_email, reg[5]),
            (self.entry_end, reg[6]),
        ):
            widget.delete(0, 'end')
            widget.insert(0, valor)

        self.lbl_titulo_form.configure(text='Editar Cliente')
        self.lbl_badge_id.configure(text=f'CLI #{self.cliente_selecionado_id}')
        self.btn_principal.configure(text='Salvar Alterações')
        self.btn_excluir.configure(state='normal')

    def limpar_formulario(self):
        self.cliente_selecionado_id = None
        self.combo_tipo.set('PF')
        self.ao_mudar_tipo_pessoa('PF')
        self.combo_status.set('Ativo')

        for campo in (self.entry_nome, self.entry_doc, self.entry_tel, self.entry_email, self.entry_end):
            campo.delete(0, 'end')

        self.tabela.selection_remove(self.tabela.selection())
        self.lbl_titulo_form.configure(text='Novo Cliente')
        self.lbl_badge_id.configure(text='AUTO ID')
        self.btn_principal.configure(text='Cadastrar Cliente')
        self.btn_excluir.configure(state='disabled')

    def preparar_novo(self):
        self.limpar_formulario()
        self.entry_nome.focus()

    def focar_painel(self):
        self.entry_busca.delete(0, 'end')
        self.atualizar_tudo()

    def acao_salvar_ou_atualizar(self):
        dados = (
            self.entry_nome.get().strip(),
            self.combo_tipo.get().strip(),
            self.entry_doc.get().strip(),
            self.entry_tel.get().strip(),
            self.entry_email.get().strip(),
            self.entry_end.get().strip(),
            self.combo_status.get().strip(),
        )

        if self.cliente_selecionado_id is None:
            sucesso, msg = op_cli.cadastrar_cliente_gui(*dados, self.banco)
        else:
            sucesso, msg = op_cli.atualizar_cliente_gui(self.cliente_selecionado_id, *dados, self.banco)

        if sucesso:
            messagebox.showinfo('Sucesso', msg)
            self.limpar_formulario()
            self.atualizar_tudo()
        else:
            messagebox.showerror('Atenção', msg)

    def acao_excluir(self):
        if self.cliente_selecionado_id and messagebox.askyesno(
            'Confirmar Exclusão', f'Remover cliente #{self.cliente_selecionado_id}?'
        ):
            sucesso, msg = op_cli.excluir_cliente_gui(self.cliente_selecionado_id, self.banco)
            if sucesso:
                messagebox.showinfo('Sucesso', msg)
                self.limpar_formulario()
                self.atualizar_tudo()
            else:
                messagebox.showerror('Erro', msg)