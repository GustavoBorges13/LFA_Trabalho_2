import sys
import traceback

class AutomatoPilha:
    def __init__(self):
        self.estado_inicial = ""
        self.simbolo_pilha_inicial = ""
        self.estados_finais = set()

        # A chave será uma tupla: (estado_atual, simbolo_entrada, topo_pilha)
        # O valor será uma lista de destinos: [(novo_estado, string_para_empilhar), ...]
        self.transicoes = {}
        self.modo_aceitacao = "pilha_vazia"

    def carregar_pda(self, caminho_arquivo):
        """Lê o arquivo de configuração do PDA."""
        try:
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                linhas = [l.strip() for l in f.readlines() if l.strip()]

            for linha in linhas:
                if linha.startswith("#"): continue
                
                partes = linha.split()
                if not partes: continue
                
                comando = partes[0].lower()

                if comando == "inicial":
                    self.estado_inicial = partes[1]
                elif comando == "pilha_ini":
                    self.simbolo_pilha_inicial = partes[1]
                elif comando == "finais":
                    self.estados_finais = set(partes[1:])
                elif comando == "aceitacao":
                    self.modo_aceitacao = partes[1].lower()
                elif comando == "transicao":
                    # Formato: transicao <origem> <input> <pop> <destino> <push>
                    q_atual = partes[1]
                    # Garante que entrada seja string, mesmo se for número "0"
                    entrada = str(partes[2])
                    if entrada in ['&', 'e', 'epsilon']: entrada = ''
                    
                    topo_pilha = partes[3]
                    if topo_pilha in ['&', 'e', 'epsilon']: topo_pilha = ''
                    
                    q_novo = partes[4]
                    
                    push = partes[5]
                    if push in ['&', 'e', 'epsilon']: push = ''
                    
                    chave = (q_atual, entrada, topo_pilha)
                    if chave not in self.transicoes:
                        self.transicoes[chave] = []
                    self.transicoes[chave].append((q_novo, push))
                    
            print(f"PDA Carregado com sucesso: Modo {self.modo_aceitacao}")
        except Exception as e:
            print(f"Erro ao carregar PDA: {e}")
            sys.exit(1)

    def aceita(self, string_entrada):
        # Garante que a entrada seja string pura
        string_entrada = str(string_entrada)
        pilha_inicial = [self.simbolo_pilha_inicial]
        
        # Cache para evitar ciclos infinitos
        visited = set()

        def backtrack(estado_atual, entrada_restante, pilha_atual):
            # snapshot do estado: (q, tamanho_restante, conteudo_pilha)
            configuracao = (estado_atual, len(entrada_restante), tuple(pilha_atual))
            
            if configuracao in visited:
                return False
            visited.add(configuracao)

            # --- Critérios de Parada ---
            if len(entrada_restante) == 0:
                if self.modo_aceitacao == "pilha_vazia":
                    if len(pilha_atual) == 0:
                        return True
                elif self.modo_aceitacao == "estado_final":
                    if estado_atual in self.estados_finais:
                        return True

            topo = pilha_atual[-1] if pilha_atual else None
            
            # --- Buscar Transições ---
            movimentos = []

            # 1. Consumindo entrada (se houver entrada e pilha não vazia)
            if len(entrada_restante) > 0 and topo is not None:
                char = entrada_restante[0] # Pega o primeiro char
                chave = (estado_atual, char, topo)
                
                if chave in self.transicoes:
                    for (prox_q, str_push) in self.transicoes[chave]:
                        movimentos.append((prox_q, entrada_restante[1:], str_push, True))

            # 2. Transição Vazia (Epsilon) na entrada (não consome char, mas pode alterar pilha)
            if topo is not None:
                chave_eps = (estado_atual, '', topo)
                if chave_eps in self.transicoes:
                    for (prox_q, str_push) in self.transicoes[chave_eps]:
                        movimentos.append((prox_q, entrada_restante, str_push, True))

            # --- Executar Backtracking ---
            for (prox_q, prox_entrada, str_push, pop_feito) in movimentos:
                nova_pilha = list(pilha_atual)
                if pop_feito:
                    nova_pilha.pop() # Remove o topo lido
                
                # Empilha string de push (ex: "XZ" -> empilha Z, depois X)
                for c in reversed(str_push):
                    nova_pilha.append(c)
                
                if backtrack(prox_q, prox_entrada, nova_pilha):
                    return True

            return False

        return backtrack(self.estado_inicial, string_entrada, pilha_inicial)

    def processar_arquivo_teste(self, arquivo_entrada, arquivo_saida):
        try:
            with open(arquivo_entrada, 'r', encoding='utf-8') as f:
                entradas = [l.strip() for l in f.readlines()]
            
            saida_linhas = []
            
            print(f"\n--- Iniciando Testes ({len(entradas)} strings) ---")
            for i, original in enumerate(entradas):
                # Ignora linhas vazias acidentais, mas processa string vazia explícita
                if not original and original != "": continue
                
                # Trata símbolo & como string vazia
                string_teste = "" if original == "&" else original
                
                try:
                    resultado = self.aceita(string_teste)
                    status = "ACEITA" if resultado else "NÃO-ACEITA"
                    linha_saida = f"String [{original}] -> {status}"
                    if resultado: linha_saida += " (*)"
                    
                    print(linha_saida)
                    saida_linhas.append(linha_saida)
                except Exception as e:
                    print(f"ERRO CRÍTICO na string '{original}': {e}")
                    traceback.print_exc()

            with open(arquivo_saida, 'w', encoding='utf-8') as f:
                f.write("\n".join(saida_linhas))
                
            print(f"\nRelatório salvo em: {arquivo_saida}")

        except Exception as e:
            print(f"Erro ao abrir arquivo de teste: {e}")

if __name__ == "__main__":
    pda = AutomatoPilha()
    pda.carregar_pda("pda_def.txt")
    pda.processar_arquivo_teste("input.txt", "saida.txt")