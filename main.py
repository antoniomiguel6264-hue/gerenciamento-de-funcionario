import operacao
import operacao_clientes
from interacao import AppFuncionarios, BANCO

if __name__ == '__main__':
    operacao.inicializar_arquivo(BANCO)
    operacao_clientes.inicializar_tabela_clientes(BANCO)
    app = AppFuncionarios()
    app.mainloop()