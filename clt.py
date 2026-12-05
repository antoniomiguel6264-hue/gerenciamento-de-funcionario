from datetime import datetime, date


def calcular_inss(salario_bruto: float, regime: str = 'CLT') -> float:
    """Calcula a contribuição progressiva do INSS conforme faixas vigentes."""
    if regime.upper() != 'CLT' or salario_bruto <= 0:
        return 0.0

    # Tabela progressiva de referência (faixa limite, alíquota)
    faixas = [
        (1518.00, 0.075),
        (2793.88, 0.09),
        (4190.83, 0.12),
        (8157.41, 0.14),
    ]

    inss_total = 0.0
    piso_anterior = 0.0

    for teto, aliquota in faixas:
        if salario_bruto > piso_anterior:
            base_faixa = min(salario_bruto, teto) - piso_anterior
            inss_total += base_faixa * aliquota
            piso_anterior = teto
        else:
            break

    return round(inss_total, 2)


def calcular_irrf(salario_bruto: float, inss: float, regime: str = 'CLT') -> float:
    """Calcula o Imposto de Renda Retido na Fonte (base = Bruto - INSS)."""
    if regime.upper() != 'CLT' or salario_bruto <= 0:
        return 0.0

    # Aplica a maior dedução entre o INSS oficial ou o desconto simplificado
    deducao_base = max(inss, 564.80)
    base_calculo = max(0.0, salario_bruto - deducao_base)

    if base_calculo <= 2259.20:
        return 0.0
    elif base_calculo <= 2826.65:
        imposto = (base_calculo * 0.075) - 169.44
    elif base_calculo <= 3751.05:
        imposto = (base_calculo * 0.15) - 381.44
    elif base_calculo <= 4664.68:
        imposto = (base_calculo * 0.225) - 662.77
    else:
        imposto = (base_calculo * 0.275) - 896.00

    return round(max(0.0, imposto), 2)


def calcular_holerite(salario_bruto: float, regime: str = 'CLT', vale_transporte: bool = False) -> dict:
    """Gera o demonstrativo mensal completo do colaborador (Bruto -> Líquido)."""
    bruto = float(salario_bruto)
    eh_clt = regime.upper() == 'CLT'

    inss = calcular_inss(bruto, regime)
    irrf = calcular_irrf(bruto, inss, regime)
    desconto_vt = round(bruto * 0.06, 2) if (eh_clt and vale_transporte) else 0.0

    total_descontos = round(inss + irrf + desconto_vt, 2)
    liquido = round(bruto - total_descontos, 2)

    return {
        'regime': regime.upper(),
        'salario_bruto': bruto,
        'inss': inss,
        'irrf': irrf,
        'vale_transporte': desconto_vt,
        'total_descontos': total_descontos,
        'salario_liquido': liquido,
    }


def calcular_encargos_empresa(salario_bruto: float, regime: str = 'CLT') -> dict:
    """Calcula os encargos e provisões mensais arcados pelo empregador."""
    bruto = float(salario_bruto)
    if regime.upper() != 'CLT':
        # Estágio não possui FGTS, 13º ou 1/3 constitucional obrigatório
        return {
            'fgts_mensal': 0.0,
            'provisao_13': 0.0,
            'provisao_ferias_terco': 0.0,
            'total_encargos': 0.0,
            'custo_total_empresa': bruto,
        }

    fgts = round(bruto * 0.08, 2)
    provisao_13 = round(bruto / 12.0, 2)
    provisao_ferias = round((bruto / 12.0) * (4 / 3), 2)  # 1/12 + 1/3 constitucional
    total_encargos = round(fgts + provisao_13 + provisao_ferias, 2)

    return {
        'fgts_mensal': fgts,
        'provisao_13': provisao_13,
        'provisao_ferias_terco': provisao_ferias,
        'total_encargos': total_encargos,
        'custo_total_empresa': round(bruto + total_encargos, 2),
    }


def _parse_data_admissao(data_str: str) -> date:
    """Converte data em formato BR (DD/MM/AAAA) ou ISO (AAAA-MM-DD)."""
    texto = str(data_str).strip()
    for fmt in ('%d/%m/%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(texto, fmt).date()
        except ValueError:
            continue
    return date.today()


def calcular_ferias_e_decimo(salario_bruto: float, data_admissao: str, regime: str = 'CLT', referencia: date = None) -> dict:
    """Calcula período aquisitivo de férias, alertas de vencimento e 13º proporcional."""
    hoje = referencia or date.today()
    admissao = _parse_data_admissao(data_admissao)
    bruto = float(salario_bruto)
    eh_clt = regime.upper() == 'CLT'

    if admissao > hoje:
        admissao = hoje

    # Total de meses completos trabalhados desde a admissão
    meses_totais = (hoje.year - admissao.year) * 12 + (hoje.month - admissao.month)
    if hoje.day < admissao.day:
        meses_totais = max(0, meses_totais - 1)

    # Ciclo aquisitivo atual (0 a 12 meses)
    ciclos_completos = meses_totais // 12
    meses_no_ciclo = meses_totais % 12

    if ciclos_completos >= 1 and meses_no_ciclo >= 10:
        status_ferias = 'CRÍTICO: Risco de férias em dobro'
    elif ciclos_completos >= 1:
        status_ferias = f'DISPONÍVEL ({ciclos_completos} período(s) adquirido(s))'
    elif meses_no_ciclo >= 10:
        status_ferias = f'ATENÇÃO: Vence em {12 - meses_no_ciclo} mês(es)'
    else:
        status_ferias = f'Em aquisição ({meses_no_ciclo}/12 meses)'

    meses_para_calculo = 12 if ciclos_completos >= 1 else meses_no_ciclo
    valor_ferias_bruto = round((bruto / 12.0) * meses_para_calculo, 2)
    adicional_terco = round(valor_ferias_bruto / 3.0, 2) if eh_clt else 0.0

    # Cálculo de 13º salário proporcional no ano corrente (considera mês se trabalhou >= 15 dias)
    if not eh_clt:
        avos_13 = 0
        decimo_bruto = 0.0
    else:
        if admissao.year < hoje.year:
            mes_inicio = 1
        else:
            mes_inicio = admissao.month if admissao.day <= 15 else admissao.month + 1

        avos_13 = max(0, min(12, hoje.month - mes_inicio + 1))
        decimo_bruto = round((bruto / 12.0) * avos_13, 2)

    return {
        'data_admissao': admissao.strftime('%d/%m/%Y'),
        'meses_empresa': meses_totais,
        'meses_ciclo_atual': 12 if ciclos_completos >= 1 else meses_no_ciclo,
        'status_ferias': status_ferias,
        'ferias_base': valor_ferias_bruto,
        'adicional_terco': adicional_terco,
        'total_ferias_estimado': round(valor_ferias_bruto + adicional_terco, 2),
        'avos_13': avos_13,
        'decimo_terceiro_proporcional': decimo_bruto,
        'primeira_parcela_13': round(decimo_bruto / 2.0, 2),
    }


def gerar_dossie_trabalhista(funcionario: dict) -> dict:
    """Consolida holerite, encargos patronais, férias e 13º de um colaborador."""
    salario = float(funcionario.get('salario', 0.0))
    regime = funcionario.get('regime', 'CLT')
    vt = bool(funcionario.get('vale_transporte', 0))
    admissao = funcionario.get('data_admissao', date.today().strftime('%d/%m/%Y'))

    return {
        'holerite': calcular_holerite(salario, regime, vt),
        'empresa': calcular_encargos_empresa(salario, regime),
        'direitos': calcular_ferias_e_decimo(salario, admissao, regime),
    }