from mesa import Agent
import random

class Patch(Agent):
    def __init__(self, unique_id, model, pos):
        super().__init__(unique_id, model)
        self.pos = pos
        self.valor = random.uniform(40, 60) 

    def step(self):
        vizinhos = self.model.grid.get_neighbors(self.pos, moore=True, include_center=True)
        moradores = [v for v in vizinhos if type(v).__name__ == "Morador"]
        
        ricos = sum(1 for m in moradores if m.classe == "Rico")
        pobres = sum(1 for m in moradores if m.classe == "Pobre")

        # Dinâmica de valorização
        if ricos > pobres:
            self.valor = min(100, self.valor + 2) 
        elif pobres > ricos:
            self.valor = max(0, self.valor - 2)
        elif len(moradores) == 0:
            # Se o terreno ficar abandonado, ele desvaloriza lentamente
            self.valor = max(0, self.valor - 1)

class Morador(Agent):
    def __init__(self, unique_id, model, classe):
        super().__init__(unique_id, model)
        self.classe = classe 
    
    def step(self):
        celulas_aqui = self.model.grid.get_cell_list_contents([self.pos])
        casa = next((c for c in celulas_aqui if type(c).__name__ == "Patch"), None)

        feliz = True
        if casa:
            if self.classe == "Rico" and casa.valor < 40:
                feliz = False
            elif self.classe == "Pobre" and casa.valor > 60:
                feliz = False
                
       
        # Ruído Sistêmico: 2% de chance do morador simplesmente querer se mudar, 
        # mesmo que a casa esteja perfeita para a classe dele.
        # Isso gera rotatividade interna e mantém o mercado vivo e aquecido
        if random.random() < 0.02:
            feliz = False
        # --------------------------
        
        if not feliz:
            mudou = False
            # Tenta achar um lugar ideal (sorteia até 30 casas aleatórias)
            for _ in range(30): 
                x = random.randrange(self.model.grid.width)
                y = random.randrange(self.model.grid.height)
                conteudo = self.model.grid.get_cell_list_contents([(x, y)])
                
                # Se a casa está vazia
                if not any(type(a).__name__ == "Morador" for a in conteudo):
                    casa_destino = next((c for c in conteudo if type(c).__name__ == "Patch"), None)
                    
                    if casa_destino:
                        # Ele só se muda se a nova casa couber no perfil dele
                        if self.classe == "Pobre" and casa_destino.valor <= 60:
                            self.model.grid.move_agent(self, (x, y))
                            mudou = True
                            break
                        elif self.classe == "Rico" and casa_destino.valor >= 40:
                            self.model.grid.move_agent(self, (x, y))
                            mudou = True
                            break
            
            # Se não conseguiu achar um lugar depois de procurar
            if not mudou:
                # O pobre é expulso da cidade por não conseguir pagar o custo de vida
                if self.classe == "Pobre":
                    self.model.grid.remove_agent(self)
                    self.model.schedule.remove(self)