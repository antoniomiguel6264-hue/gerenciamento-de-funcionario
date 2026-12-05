import customtkinter as ctk
from tkinter import messagebox
import operacao
from tema import (
    COR_PRETO_BG, COR_PRETO_SHELL, COR_PRETO_CARD,
    COR_CREME, COR_TEXTO_PRETO, COR_LIMAO, COR_LIMAO_HOVER
)


def exibir_modal_clt(master, matricula, banco='empresa.db'):
    if not matricula:
        messagebox.showinfo(
            'Selecione um Colaborador',
            'Clique em um funcionário na tabela primeiro para visualizar seu Holerite e Direitos CLT.',
            parent=master
        )
        return

    dossie = operacao.obter_dossie_clt_gui(matricula, banco)
    if not dossie:
        messagebox.showerror('Erro', 'Não foi possível carregar os dados trabalhistas.', parent=master)
        return

    func = dossie['funcionario']
    hol = dossie['holerite']
    emp = dossie['empresa']
    dir_clt = dossie['direitos']

    modal = ctk.CTkToplevel(master)
    modal.title(f"Holerite & Direitos — {func['nome']}")
    modal.geometry('520x610')
    modal.configure(fg_color=COR_PRETO_SHELL)
    modal.transient(master)
    modal.grab_set()

    topo = ctk.CTkFrame(modal, fg_color=COR_PRETO_CARD, corner_radius=14)
    topo.pack(fill='x', padx=18, pady=(16, 10))

    ctk.CTkLabel(
        topo, text=f"{func['nome']}  (#{func['matricula']})",
        font=ctk.CTkFont(size=16, weight='bold'), text_color=COR_LIMAO
    ).pack(anchor='w', padx=14, pady=(10, 2))

    ctk.CTkLabel(
        topo,
        text=f"{func['cargo']}  •  Regime: {func['regime']}  •  Admissão: {dir_clt['data_admissao']}",
        font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME
    ).pack(anchor='w', padx=14, pady=(0, 10))

    # Bloco 1: Holerite Mensal
    card_hol = ctk.CTkFrame(modal, fg_color=COR_CREME, corner_radius=14)
    card_hol.pack(fill='x', padx=18, pady=6)

    ctk.CTkLabel(
        card_hol, text='DEMONSTRATIVO DE PAGAMENTO (MENSAL)',
        font=ctk.CTkFont(size=12, weight='bold'), text_color=COR_TEXTO_PRETO
    ).pack(anchor='w', padx=14, pady=(10, 4))

    linhas_hol = [
        ('Salário Bruto Base:', f"+ R$ {hol['salario_bruto']:,.2f}"),
        ('Desconto INSS:', f"- R$ {hol['inss']:,.2f}"),
        ('Desconto IRRF:', f"- R$ {hol['irrf']:,.2f}"),
        ('Vale-Transporte (6%):', f"- R$ {hol['vale_transporte']:,.2f}"),
    ]
    for rotulo, val in linhas_hol:
        row_f = ctk.CTkFrame(card_hol, fg_color='transparent')
        row_f.pack(fill='x', padx=14, pady=1)
        ctk.CTkLabel(row_f, text=rotulo, text_color='#3A3732', font=ctk.CTkFont(size=12)).pack(side='left')
        ctk.CTkLabel(row_f, text=val, text_color=COR_TEXTO_PRETO, font=ctk.CTkFont(size=12, weight='bold')).pack(side='right')

    faixa_liq = ctk.CTkFrame(card_hol, fg_color=COR_PRETO_BG, corner_radius=10)
    faixa_liq.pack(fill='x', padx=12, pady=(8, 12))
    ctk.CTkLabel(
        faixa_liq, text='SALÁRIO LÍQUIDO A RECEBER',
        font=ctk.CTkFont(size=11, weight='bold'), text_color=COR_CREME
    ).pack(side='left', padx=12, pady=8)
    ctk.CTkLabel(
        faixa_liq, text=f"R$ {hol['salario_liquido']:,.2f}",
        font=ctk.CTkFont(size=16, weight='bold'), text_color=COR_LIMAO
    ).pack(side='right', padx=12, pady=8)

    # Bloco 2: Férias e 13º
    card_dir = ctk.CTkFrame(modal, fg_color=COR_PRETO_CARD, corner_radius=14, border_width=1, border_color='#2C2C2C')
    card_dir.pack(fill='x', padx=18, pady=6)

    ctk.CTkLabel(
        card_dir, text='FÉRIAS E 13º SALÁRIO PROPORCIONAL',
        font=ctk.CTkFont(size=12, weight='bold'), text_color=COR_LIMAO
    ).pack(anchor='w', padx=14, pady=(10, 4))

    ctk.CTkLabel(
        card_dir, text=f"Status Férias: {dir_clt['status_ferias']}",
        font=ctk.CTkFont(size=12, weight='bold'), text_color=COR_CREME
    ).pack(anchor='w', padx=14, pady=2)

    ctk.CTkLabel(
        card_dir,
        text=f"Férias Acumuladas + 1/3 Constitucional: R$ {dir_clt['total_ferias_estimado']:,.2f}",
        font=ctk.CTkFont(size=12), text_color='#CFC7B8'
    ).pack(anchor='w', padx=14, pady=2)

    ctk.CTkLabel(
        card_dir,
        text=f"13º Proporcional ({dir_clt['avos_13']}/12 avos): R$ {dir_clt['decimo_terceiro_proporcional']:,.2f}  "
             f"(1ª Parc.: R$ {dir_clt['primeira_parcela_13']:,.2f})",
        font=ctk.CTkFont(size=12), text_color='#CFC7B8'
    ).pack(anchor='w', padx=14, pady=(2, 12))

    # Bloco 3: Encargos da Empresa
    card_emp = ctk.CTkFrame(modal, fg_color=COR_PRETO_CARD, corner_radius=14, border_width=1, border_color='#2C2C2C')
    card_emp.pack(fill='x', padx=18, pady=6)

    ctk.CTkLabel(
        card_emp, text='ENCARGOS E PROVISÕES DO EMPREGADOR',
        font=ctk.CTkFont(size=12, weight='bold'), text_color=COR_CREME
    ).pack(anchor='w', padx=14, pady=(10, 4))

    ctk.CTkLabel(
        card_emp,
        text=f"FGTS Mensal (8%): R$ {emp['fgts_mensal']:,.2f}   |   "
             f"Provisão 13º + Férias/1/3: R$ {(emp['provisao_13'] + emp['provisao_ferias_terco']):,.2f}",
        font=ctk.CTkFont(size=11), text_color='#A09B90'
    ).pack(anchor='w', padx=14)

    ctk.CTkLabel(
        card_emp,
        text=f"Custo Total Mensal para a Empresa: R$ {emp['custo_total_empresa']:,.2f}",
        font=ctk.CTkFont(size=13, weight='bold'), text_color=COR_LIMAO
    ).pack(anchor='w', padx=14, pady=(4, 12))


def exibir_modal_cargos(master, ao_atualizar_callback, banco='empresa.db'):
    modal = ctk.CTkToplevel(master)
    modal.title('Plano de Cargos e Salários')
    modal.geometry('440x480')
    modal.configure(fg_color=COR_PRETO_SHELL)
    modal.transient(master)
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

    def renderizar():
        mapa = operacao.listar_cargos_gui(banco)
        caixa_lista.configure(state='normal')
        caixa_lista.delete('1.0', 'end')
        for cargo, sal in mapa.items():
            caixa_lista.insert('end', f'{cargo:<26} | R$ {sal:>10,.2f}\n')
        caixa_lista.configure(state='disabled')
        ao_atualizar_callback(mapa)

    def salvar_piso():
        sucesso, msg = operacao.salvar_cargo_gui(
            entry_novo_cargo.get(), entry_novo_piso.get(), banco
        )
        if sucesso:
            entry_novo_cargo.delete(0, 'end')
            entry_novo_piso.delete(0, 'end')
            renderizar()
            messagebox.showinfo('Sucesso', msg, parent=modal)
        else:
            messagebox.showerror('Erro', msg, parent=modal)

    ctk.CTkButton(
        card_novo, text='Salvar / Atualizar Piso',
        fg_color=COR_LIMAO, hover_color=COR_LIMAO_HOVER,
        text_color=COR_TEXTO_PRETO, font=ctk.CTkFont(weight='bold'),
        command=salvar_piso
    ).pack(fill='x', padx=12, pady=(6, 12))

    renderizar()