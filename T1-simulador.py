import heapq
import random

class SimuladorRedeFilas:
    def __init__(self, config, semente=1):
        self.tempo_atual = 0.0
        self.aleatorios_usados = 0
        self.limite_aleatorios = 100000
        random.seed(semente)
        
        # Configuração das Filas
        self.filas = config['queues']
        self.estados = {id_fila: {} for id_fila in self.filas}
        self.clientes_na_fila = {id_fila: 0 for id_fila in self.filas}
        self.perdas = {id_fila: 0 for id_fila in self.filas}
        self.ultimo_tempo_evento = {id_fila: 0.0 for id_fila in self.filas}
        
        # Escalonador (Heap de eventos: (tempo, tipo, origem, destino))
        self.escalonador = []
        
        # Agendar primeira chegada
        for id_fila, tempo_chegada in config['arrivals'].items():
            heapq.heappush(self.escalonador, (tempo_chegada, 'CHEGADA', None, id_fila))

    def gerar_aleatorio(self, mini, maxi):
        if self.aleatorios_usados >= self.limite_aleatorios:
            return None
        self.aleatorios_usados += 1
        return mini + (maxi - mini) * random.random()

    def sortear_rota(self, id_fila):
        prob = random.random()
        self.aleatorios_usados += 1
        
        soma = 0.0
        rotas = self.filas[id_fila].get('routes', {})
        # Se não houver rotas definidas, assume saída do sistema (-1)
        if not rotas:
            return -1
            
        for destino, p in rotas.items():
            soma += p
            if prob < soma:
                return destino
        return -1

    def contabilizar_tempo(self, id_fila):
        tempo_decorrido = self.tempo_atual - self.ultimo_tempo_evento[id_fila]
        n = self.clientes_na_fila[id_fila]
        self.estados[id_fila][n] = self.estados[id_fila].get(n, 0.0) + tempo_decorrido
        self.ultimo_tempo_evento[id_fila] = self.tempo_atual

    def executar(self):
        while self.aleatorios_usados < self.limite_aleatorios and self.escalonador:
            tempo, tipo, origem, destino = heapq.heappop(self.escalonador)
            self.tempo_atual = tempo

            if tipo == 'CHEGADA':
                self.contabilizar_tempo(destino)
                if self.clientes_na_fila[destino] < self.filas[destino]['capacity']:
                    self.clientes_na_fila[destino] += 1
                    if self.clientes_na_fila[destino] <= self.filas[destino]['servers']:
                        # Agenda saída/passagem
                        t_servico = self.gerar_aleatorio(self.filas[destino]['minService'], self.filas[destino]['maxService'])
                        if t_servico is not None:
                            prox_destino = self.sortear_rota(destino)
                            heapq.heappush(self.escalonador, (self.tempo_atual + t_servico, 'PASSAGEM', destino, prox_destino))
                else:
                    self.perdas[destino] += 1
                
                # Agenda próxima chegada se for entrada externa
                if origem is None:
                    t_chegada = self.gerar_aleatorio(self.filas[destino]['minArrival'], self.filas[destino]['maxArrival'])
                    if t_chegada is not None:
                        heapq.heappush(self.escalonador, (self.tempo_atual + t_chegada, 'CHEGADA', None, destino))

            elif tipo == 'PASSAGEM':
                # Sai da origem
                self.contabilizar_tempo(origem)
                self.clientes_na_fila[origem] -= 1
                if self.clientes_na_fila[origem] >= self.filas[origem]['servers']:
                    t_servico = self.gerar_aleatorio(self.filas[origem]['minService'], self.filas[origem]['maxService'])
                    if t_servico is not None:
                        prox_dest = self.sortear_rota(origem)
                        heapq.heappush(self.escalonador, (self.tempo_atual + t_servico, 'PASSAGEM', origem, prox_dest))
                
                # Entra no destino (se não for exterior -1)
                if destino != -1:
                    self.contabilizar_tempo(destino)
                    if self.clientes_na_fila[destino] < self.filas[destino]['capacity']:
                        self.clientes_na_fila[destino] += 1
                        if self.clientes_na_fila[destino] <= self.filas[destino]['servers']:
                            t_servico = self.gerar_aleatorio(self.filas[destino]['minService'], self.filas[destino]['maxService'])
                            if t_servico is not None:
                                prox_dest = self.sortear_rota(destino)
                                heapq.heappush(self.escalonador, (self.tempo_atual + t_servico, 'PASSAGEM', destino, prox_dest))
                    else:
                        self.perdas[destino] += 1

    def reportar(self):
        print(f"Tempo Global de Simulação: {self.tempo_atual:.4f}")
        for f in self.filas:
            print(f"\n--- Resultados Fila {f} ---")
            print(f"Perdas: {self.perdas[f]}")
            print("Estado | Tempo Acumulado | Probabilidade")
            for estado in sorted(self.estados[f].keys()):
                tempo = self.estados[f][estado]
                prob = (tempo / self.tempo_atual) * 100
                print(f"  {estado:2d}   | {tempo:15.4f} | {prob:6.2f}%")

# Configuração baseada na sua imagem do trabalho
configuracao = {
    'arrivals': {'Q1': 2.0},
    'queues': {
        'Q1': {
            'servers': 1, 'capacity': 9999,
            'minArrival': 2.0, 'maxArrival': 4.0,
            'minService': 1.0, 'maxService': 2.0,
            'routes': {'Q2': 0.8, 'Q3': 0.2}
        },
        'Q2': {
            'servers': 2, 'capacity': 5,
            'minService': 4.0, 'maxService': 6.0,
            'routes': {'Q1': 0.3, 'Q3': 0.5} # 20% restantes vão para EXIT (-1)
        },
        'Q3': {
            'servers': 2, 'capacity': 10,
            'minService': 5.0, 'maxService': 15.0,
            'routes': {'Q2': 0.7} # 30% restantes vão para EXIT (-1)
        }
    }
}

sim = SimuladorRedeFilas(configuracao)
sim.executar()
sim.reportar()