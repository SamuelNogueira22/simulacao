from mesa.visualization.modules import CanvasGrid, ChartModule, TextElement
from mesa.visualization.ModularVisualization import ModularServer
from model import GentrificacaoModel

def portray(agent):

    tipo = type(agent).__name__

    if tipo == "Patch":
        if agent.valor > 60:
            color = "#ffcccc"
        elif agent.valor > 40:
            color = "#ffffcc" 
        else:
            color = "#ccffcc" 
        return {"Shape": "rect", "Color": color, "Filled": True, "w": 1, "h": 1, "Layer": 0}
        
    elif tipo == "Morador":
        color = "purple" if agent.classe == "Rico" else "blue"
        return {"Shape": "circle", "Color": color, "Filled": True, "r": 0.6, "Layer": 1}

class InfoPainel(TextElement):
    def render(self, model):
        bairros = [a for a in model.schedule.agents if type(a).__name__ == "Patch"]
        moradores = [a for a in model.schedule.agents if type(a).__name__ == "Morador"]

        preco_medio = (sum(b.valor for b in bairros) / len(bairros)) * 10
        qtd_moradores = len(moradores)

        return f"""
        <div style="font-family: Arial, sans-serif; padding: 10px;">
            <h3 style="margin-top: 0;">Indicadores</h3>
            <b>Populacao atual:</b> {qtd_moradores} moradores<br>
            <b>Preco medio do aluguel:</b> R$ {preco_medio:.2f}<br>
            <b>Meses passados:</b> {model.schedule.steps}<br>
            <hr>
            
            <h3>Cores do Mapa (Aluguel)</h3>
            <span style="background-color: #ffcccc; padding: 2px 10px; border: 1px solid #ccc;">&nbsp;</span> <b>Caro</b> (Area Nobre)<br><br>
            <span style="background-color: #ffffcc; padding: 2px 10px; border: 1px solid #ccc;">&nbsp;</span> <b>Medio</b> (Classe Media)<br><br>
            <span style="background-color: #ccffcc; padding: 2px 10px; border: 1px solid #ccc;">&nbsp;</span> <b>Barato</b> (Periferia)<br>
            <hr>
            
            <h3>Cores dos Moradores</h3>
            <span style="color: purple; font-size: 18px;">⬤</span> <b>Alta Renda</b><br>
            <span style="color: blue; font-size: 18px;">⬤</span> <b>Baixa Renda</b><br>
        </div>
        """

grafico = ChartModule([{"Label": "Preco Medio do Aluguel", "Color": "Red"}])

grid = CanvasGrid(portray, 30, 30, 600, 600)
info = InfoPainel()

server = ModularServer(
    GentrificacaoModel,
    [info, grid, grafico],
    "Simulacao de Segregacao Urbana",
    {"width": 30, "height": 30}
)