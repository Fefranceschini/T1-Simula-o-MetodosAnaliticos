# T1-Simulação e MetodosAnaliticos
Este projeto é um simulador de rede de filas, que calcula o comportamento de clientes em uma rede de várias filas (como caixas de supermercado ou roteadores de internet).

## O que o simulador faz?
O programa calcula:
1. Quanto tempo as filas ficaram vazias ou cheias.
2. Quantos clientes foram perdidos por falta de espaço.
3. A probabilidade de encontrar um número "X" de pessoas em cada fila.

## Como usar
1. Certifique-se de ter o **Python** instalado no computador.
2. Salve o código do simulador em um arquivo chamado `T1-simulador.py`.
3. No terminal ou CMD, dentro da pasta do arquivo, digite:
   ```bash
   python T1-simulador.py

## Configuração do Teste
O código já vem configurado com os dados do trabalho:
Fila 1: Recebe clientes do exterior. Atendimento rápido.
Fila 2: Recebe clientes da Fila 1. Tem 2 atendentes e espaço para 5 pessoas.
Fila 3: O principal gargalo, com atendimento lento e espaço para 10 pessoas.
Limite: A simulação para exatamente após usar 100.000 números aleatórios.

## Onde ver os resultados?
Assim que o código rodar, os resultados aparecerão na tela divididos por fila.
Procure por "Perdas" para ver quantos clientes foram descartados.
Procure por "Probabilidade" para ver a ocupação de cada fila.
