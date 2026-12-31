# GeoToolkit Planimétrico — versão inicial

Aplicativo desktop Python para Windows. Cria projetos locais, calcula geometria UTM e exporta planta A3 e memorial A4 em PDF.

## Iniciar

Instale Python 3 com Tkinter e a opção de adicionar Python ao PATH. Abra `iniciar.bat`. Na primeira execução, o programa cria um ambiente virtual e instala as dependências pela internet.

## Utilizar

1. Abra o programa. O projeto inicial contém coordenadas de demonstração.
2. Preencha os dados do projeto.
3. Na aba de vértices, informe uma linha por ponto no formato `P1;208088.618;9635678.795;Confrontante do lado P1-P2`. A ordem define o perímetro e o último ponto fecha no primeiro.
4. Alternativamente, importe um polígono KML/KMZ. A importação substitui os vértices e confrontantes da tela.
5. Confira o fuso, calcule e salve o projeto JSON.
6. Exporte os PDFs para a pasta desejada.

## Escopo e limites

- Suporta um contorno simples em SIRGAS 2000 / UTM, fusos 18 a 25 no hemisfério Sul.
- A importação utiliza o anel externo de polígonos KML. Furos, linhas e contornos compostos exigem tratamento futuro.
- Área e distâncias são planas em UTM. Os azimutes são de quadrícula.
- A planta usa escala automática. O quadro completo de segmentos acompanha a planta em folhas adicionais.
- A folha ainda não inclui imagem aérea, estradas desenhadas, cotas com ajuste automático de colisões ou carimbo personalizável.
- Os PDFs são rascunhos para conferência pelo responsável técnico. A importação de KML não aumenta a precisão do levantamento.

## Testes

Com as dependências instaladas, execute `python -m unittest -v`.

## Estrutura

- `app.py` interface desktop
- `model.py` dados e cálculos
- `importer.py` leitura KML/KMZ e projeção
- `documents.py` geração de PDFs
- `test_model.py` testes automatizados

## Mapa do terreno

Abra a aba **Mapa do terreno** para visualizar os vértices. Use a roda para zoom,
o botão direito para mover e clique em um vértice para editá-lo. A aba carrega
os dados atuais ao ser aberta. O botão Atualizar recarrega a geometria.

## Planta A3

A folha inclui hachura vetorial, cotas externas, norte de quadrícula,
quadro de coordenadas e carimbo técnico. O quadro anexo contém todos os
segmentos e confrontantes. Confira cotas em polígonos côncavos ou muito
pequenos, onde ainda pode haver sobreposição de rótulos.

## Personalização da folha

Use **Folha** para escolher uma imagem JPG/PNG de localização, ativar ou
desativar hachuras e cotas e definir a escala. A imagem é incorporada ao
projeto JSON para facilitar o transporte. Ela é exibida como referência visual
com proporção preservada, sem georreferenciamento. Escala vazia usa ajuste
automático. Uma escala que não cabe na folha é recusada.

## Arraste de vértices

No **Mapa do terreno**, arraste um vértice com o botão esquerdo. O contorno
é validado ao soltar. Pressione Escape durante o arraste para cancelar.
**Desfazer arraste** restaura a última posição válida. As coordenadas são
gravadas com precisão de milímetros durante o arraste.

## Prévia e valores por extenso

**Prévia do memorial** exibe o mesmo conteúdo usado na exportação PDF.
Áreas, perímetro e distâncias incluem valores por extenso. A prévia permite editar parágrafos e salvar a revisão no projeto.

## Formatos e escala da planta

Em **Folha**, escolha automático ou A3, A2, A1 e A0. A escala pode ser
automática ou informada como denominador, por exemplo 500 para 1:500.
**Usar sugestão** aplica o formato e a escala recomendados.

A recomendação considera a extensão do contorno, o espaço útil de desenho
e o menor segmento impresso. Prefere o menor formato que permita escala até
1:5000 e segmentos de pelo menos 12 mm. Para terrenos maiores ou mais densos,
prioriza a legibilidade do menor segmento. A recomendação é uma heurística
e deve ser conferida na prévia do PDF.

Textos e linhas são dimensionados em unidades de impressão. As cotas acompanham
a geometria na escala escolhida e usam tamanhos de letra limitados para manter
a leitura. Escalas que não cabem são recusadas. Os formatos são horizontais.

## Prévia de impressão

**Prévia da planta** abre o PDF gerado, com navegação entre páginas, zoom,
ajuste à janela e exportação. As cotas tentam posições externas alternativas
para reduzir colisões entre rótulos e nomes dos vértices. Contornos muito
densos ainda exigem conferência visual.


## Edição do memorial

Em **Prévia do memorial**, edite o texto e salve a edição. O projeto JSON
preserva a revisão. Alterações nos dados do imóvel, nos vértices ou nas
confrontações tornam a revisão desatualizada. Nesse caso, a exportação
solicita confirmação para usar o texto regenerado.

## Validação topográfica

O botão **Validar** compara medidas de quadrícula e geodésicas no
elipsoide do referencial, informa convergência meridiana e fator de escala
por vértice e permite salvar o relatório TXT. Os avisos são verificações
básicas e não certificam a precisão do levantamento.

## Exportação DXF

**Exportar DXF** gera um desenho R2010 em metros no espaço do modelo,
preservando as coordenadas UTM. As camadas TERRENO, VERTICES, COTAS e
TEXTOS podem ser editadas no CAD. O referencial é identificado no desenho.
A altura dos textos usa a escala de folha selecionada.

## Editor visual da prancha

**Editor da prancha** permite arrastar os quadros, o carimbo e a imagem
quando presente. **Aplicar** salva as posições no projeto. **Restaurar**
recupera a disposição padrão. O editor verifica margens e sobreposição
entre blocos e com a região do terreno. Consulte a prévia de impressão
para conferir a composição final.

## Camadas da planta

Em **Camadas**, controle a visibilidade do contorno, vértices, hachura,
cotas, norte e escala, quadros, carimbo e imagem. As escolhas são salvas
no projeto e aplicadas à prévia e ao PDF. Ocultar quadros também remove
as folhas anexas de segmentos da planta.

## Confrontantes no mapa

Clique em um lado no **Mapa do terreno** e escolha **Confrontante**.
O campo aceita texto novo ou um confrontante já cadastrado em outro lado.
A alteração atualiza o projeto e o memorial gerado.

## Importação CSV/TXT

Use **Importar CSV/TXT** para carregar coordenadas UTM na ordem do perímetro.
O formato recomendado usa ponto e vírgula e cabeçalho:

```text
Código;E;N;Confrontante
P1;208000,25;9635000,50;Estrada
P2;208010;9635000;Vizinho
P3;208000;9635010;Vizinho
```

Também são aceitos arquivos separados por tabulação, vírgula ou espaços.
Sem cabeçalho, a ordem é código, E, N e confrontante opcional. Em CSV
separado por vírgula, use ponto decimal. Confira o fuso do projeto após importar.

## Acabamento visual

A planta usa quadro integrado com células, carimbo dividido em campos,
identificação interna do imóvel e imagem de localização ampliada.
O memorial usa texto justificado, títulos centralizados, bloco de
coordenadas e destaques tipográficos. A imagem permanece uma referência visual.

### Refinamento gráfico

A planta inclui moldura dupla, identificação circular dos vértices,
cotas em tom distinto, barra de escala gráfica e linhas alternadas no quadro.
A imagem aérea é enquadrada com borda e proporção preservada. O memorial
mantém o bloco final de assinatura junto à data quando possível.

## Margens de apresentação

A moldura da planta segue as margens da Tabela 4 da ABNT NBR 16752:2020
para A0 a A3: 20 mm à esquerda e 10 mm nos demais lados. A linha da moldura
usa 1,0 mm em A0/A1 e 0,7 mm em A2/A3. O editor respeita esses limites.

O memorial A4 adota 30 mm à esquerda e no topo e 20 mm à direita e embaixo,
como modelo de anverso. Exigências específicas do órgão receptor podem variar.
A aplicação dessas margens não certifica conformidade integral com a norma.

## Memorial em Word

**Exportar Word** salva o memorial editável em DOCX, usando os mesmos dados
e a revisão do memorial utilizados no PDF. **Exportar PDFs** continua a
gerar a planta e o memorial em PDF. A opção **Exportar DXF** gera a planta
CAD em metros. A exportação DWG direta ainda não está disponível.

## Assinatura do memorial

PDF e Word centralizam a linha e a identificação do responsável técnico.
O bloco reserva 30 mm de espaço vertical antes da linha para aplicação
de assinatura digital. O posicionamento final da assinatura depende
do serviço utilizado.

## Instalador Windows

O instalador distribui o aplicativo com suas dependências, sem exigir Python
no computador de destino. A instalação é por usuário e inclui desinstalador.

Para gerar uma nova versão, instale Python, as dependências do projeto,
PyInstaller e Inno Setup 6. Depois execute:

```powershell
python -m pip install -r requirements.txt
python -m pip install pyinstaller
.\packaging\build.ps1
```

O resultado fica em `build-installer/setup/`. É possível informar o caminho
do compilador com o parâmetro `-InnoCompiler`.

## Composição e confrontantes

A disposição da planta escala com o formato da folha. Em **Folha**, os
botões de formato aplicam a escala de encaixe correspondente. Em
**Confrontantes**, selecione segmentos e informe ou reutilize o nome do
confrontante. A edição também está disponível pelo mapa.

## Imagem de satélite

O botão **Imagem de satélite** abre uma prévia e permite importar,
substituir ou remover JPG, PNG, TIFF e WebP. Clique em **Aplicar** e salve
o projeto. A imagem é incorporada como referência visual na planta.
A importação não realiza georreferenciamento da imagem.
