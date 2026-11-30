import função

funcionarios=[]
proxima_matricula=1001
arq='historico.txt'
#verifica se o arquivo existe

if not  função.arquivo(arq):
    função.criarArquivo(arq)


while True:
    
    função.linha('GERENCIAMENTO DE FUNCIONARIO ')
    função.menu()
  
    try:
     op=int(input("escolha uma opção:"))
    except (ValueError,TypeError):
        print("\033[31mdigite apenas numeros \033[m")
    else:
    
        #condições
        if op == 1:
             função.linha('---|CADASTRAR|---')
             proxima_matricula=função.cadastro(funcionarios,proxima_matricula,arq)
        elif op == 2:
            função.listar_arquivo(arq)
        elif op == 3:
            função.consultar_arquivo(arq)
        elif op == 4:
            função.atualizar_arquivo(arq)
        elif op == 5:
            função.excluir_arquivo(arq)
        elif op == 6:
            função.orcamento_por_cargo(arq)
        elif op == 0:
            função.linha('---|SAIR|---')
            break
        else:
             print('opção invalida')