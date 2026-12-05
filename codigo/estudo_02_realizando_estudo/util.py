import pandas as pd
import re
#  Carregar o dataset normalizado
CAMINHO_MAP = "../../documentacao/PeNSE — map_codigo_descricao.csv"
class Util:

  @staticmethod
  def carregar_mapa_codigos() -> dict:
    """Lê um CSV com as colunas 'codigo' e 'descricao' e retorna um dicionário."""

    df = pd.read_csv(CAMINHO_MAP, sep=";", dtype={"codigo": str})

    # Remove espaços extras caso existam
    df["codigo"] = df["codigo"].str.strip()

    # Remove códigos duplicados mantendo o primeiro e ignora linhas sem código
    df = df.dropna(subset=["codigo"]).drop_duplicates(
        subset=["codigo"], keep="first"
    )

    return dict(zip(df["codigo"], df["descricao"]))


  @staticmethod
  def obter_descricao( codigo, padrao: str = "Código não encontrado") -> str:
    mapa = Util.carregar_mapa_codigos()
    """Retorna a descrição associada ao código informado."""
    if pd.isna(codigo):
      return padrao
    chave = str(codigo).strip()
    return mapa.get(chave, padrao)
  
  
 
#descricao = obter_descricao("B01003")
  #carregar_mapa_codigos()
#print("Descrição:", descricao)

  @staticmethod
  def converter_codigos_para_descricao(df: pd.DataFrame, colunas: list) -> pd.DataFrame:     
     """ Converte códigos de variáveis encontrados dentro de strings (regras da árvore)
      para suas descrições correspondentes, preservando o restante do texto.
      """
     mapa = Util.carregar_mapa_codigos()
     for coluna in colunas:
          if coluna in df.columns:
              df[coluna] = df[coluna].apply(lambda x: Util.substituir_codigos(x, mapa))

     return df
      
  @staticmethod
  def substituir_codigos(texto, mapa: dict) -> str:
     
    # Padrão para localizar códigos de variável dentro da string da regra
    # Ajuste a regex conforme o formato dos seus códigos (ex: B06001A, B12005, etc.)   
    padrao = re.compile(r'\b([A-Z][0-9]+[A-Z0-9]*)\b')       
    if pd.isna(texto):
        return texto
    def replacer(match):
        codigo = match.group(1)
        return mapa.get(codigo, codigo)  # substitui se encontrar, mantém se não
    return padrao.sub(replacer, str(texto))
      