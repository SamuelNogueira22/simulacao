from mesa import Model
from mesa.time import RandomActivation
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
from agents import Patch, Morador
import random

class GentrificacaoModel(Model):
    def __init__(self, width=30, height=30):
        super().__init__()
        self.grid = MultiGrid(width, height, True)
        self.schedule = RandomActivation(self)
        self.running = True
        
        # O current_id rastreia o ID para novos imigrantes no futuro
        self.current_id = 0 
        
        total_casas = width * height
        taxa_ocupacao = random.uniform(0.75, 0.90) 
        total_moradores = int(total_casas * taxa_ocupacao)
        
        proporcao_ricos = random.uniform(0.30, 0.45)
        num_ricos = int(total_moradores * proporcao_ricos)
        num_pobres = total_moradores - num_ricos
        
        self.datacollector = DataCollector(
            model_reporters={
                "Preco Medio do Aluguel": lambda m: (sum(a.valor for a in m.schedule.agents if type(a).__name__ == "Patch") / (m.grid.width * m.grid.height)) * 10
            }
        )
        
        for x in range(width):
            for y in range(height):
                patch = Patch(self.current_id, self, (x, y))
                self.grid.place_agent(patch, (x, y))
                self.schedule.add(patch)
                self.current_id += 1
                
        todas_coordenadas = [(x, y) for x in range(width) for y in range(height)]
        random.shuffle(todas_coordenadas)
                
        for _ in range(num_ricos):
            rico = Morador(self.current_id, self, "Rico")
            self.schedule.add(rico)
            self.grid.place_agent(rico, todas_coordenadas.pop())
            self.current_id += 1
            
        for _ in range(num_pobres):
            pobre = Morador(self.current_id, self, "Pobre")
            self.schedule.add(pobre)
            self.grid.place_agent(pobre, todas_coordenadas.pop())
            self.current_id += 1

    def step(self):
        # Avalia a atratividade da cidade
        bairros = [a for a in self.schedule.agents if type(a).__name__ == "Patch"]
        if bairros:
            preco_medio = sum(b.valor for b in bairros) / len(bairros)
        else:
            preco_medio = 50

        # LÓGICA DE MIGRAÇÃO 
        if preco_medio > 55:
            # Se a cidade está "valorizada", atrai mais gente
            taxa_entrada = 4 
        else:
            # Se está em baixa, atrai pouca gente
            taxa_entrada = 1 

        # Acha casas totalmente vazias
        vazias = []
        for conteudo, x, y in self.grid.coord_iter():
            if not any(type(a).__name__ == "Morador" for a in conteudo):
                vazias.append((x, y))

        # Adiciona imigrantes
        for _ in range(taxa_entrada):
            if vazias:
                pos = random.choice(vazias)
                vazias.remove(pos)

                # Novos moradores têm 40% de chance de ser Alta Renda
                classe_nova = "Rico" if random.random() < 0.4 else "Pobre"
                novo_morador = Morador(self.current_id, self, classe_nova)

                self.schedule.add(novo_morador)
                self.grid.place_agent(novo_morador, pos)
                self.current_id += 1

        self.datacollector.collect(self)
        self.schedule.step()