import pandas as pd
import re
from constantes import Constantes
from carregamento import Carregamento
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
     df_cat =  pd.read_csv(Constantes.ENDERECO_TABELA_DESCRICAO_CATEORIAS,
                 sep=";", dtype=str)
     df_cat = df_cat.astype(str)

     mapa = Util.carregar_mapa_codigos()
     df = Util.interpretar_coluna_regras(df, "regra", df_cat)

     for coluna in colunas:
          if coluna in df.columns:
              #df[coluna] = df[coluna].apply(lambda x: Util.interpretar_regra_com_categorias(x))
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


  @staticmethod
  def interpretar_regra_com_categorias(regra: str, df_cat: pd.DataFrame) -> str:
      """
      Interpreta uma regra gerada pela árvore de decisão, substituindo os valores
      de categoria pelo nome correspondente encontrado no arquivo de categorias.

      Exemplo de entrada:
          "B06001A = sim E B07009 ≠ sim E B04011B06 ≠ SALTO E B08015 ≠ SALTO E B01010A ≠ 2"

      Parâmetros:
          regra              : string contendo a regra a ser interpretada
          df_cat             : DataFrame contendo as descrições das categorias

      Retorno:
          string com os valores de categoria substituídos pelos nomes correspondentes
      """

      # --- 1. Carregar tabela de categorias ---
 

      # Normalizar colunas: strip e upper para evitar problemas de espaço/case
      df_cat.columns = df_cat.columns.str.strip().str.upper()
      df_cat["VARIAVEL"]        = df_cat["VARIAVEL"].str.strip().str.upper()
      df_cat["VALOR_CATEGORIA"] = df_cat["VALOR_CATEGORIA"].str.strip().str.upper()
      df_cat["CATEGORIA"]       = df_cat["CATEGORIA"].str.strip()

      # Montar dicionário de lookup: (VARIAVEL, VALOR_CATEGORIA) → CATEGORIA
      lookup = {
          (row["VARIAVEL"], row["VALOR_CATEGORIA"]): row["CATEGORIA"]
          for _, row in df_cat.iterrows()
      }

      # --- 2. Padrão para capturar cada condição da regra ---
      # Captura: <VARIAVEL> <OPERADOR> <VALOR>
      # Operadores aceitos: =, ≠, <=, >=, <, >
      padrao = re.compile(
          r'([A-Za-z][A-Za-z0-9]+)'   # código da variável  (ex: B06001A)
          r'\s*'
          r'(≠|<=|>=|=|<|>)'          # operador comparativo
          r'\s*'
          r'([^\sEe≠=<>]+)',           # valor da categoria (tudo até espaço ou operador)
          re.IGNORECASE
      )

      def substituir_condicao(match):
          variavel = match.group(1).strip().upper()
          operador = match.group(2).strip()
          valor    = match.group(3).strip().upper()

          # Buscar descrição da categoria no lookup
          descricao = lookup.get((variavel, valor))

          if descricao:
              return f"{match.group(1)} {operador} {descricao}"
          else:
              # Sem correspondência: mantém o valor original
              return match.group(0)

      # --- 3. Aplicar substituição na regra ---
      regra_interpretada = padrao.sub(substituir_condicao, regra)

      return regra_interpretada


  # ── Versão para aplicar em um DataFrame inteiro (coluna de regras) ──────────
  @staticmethod
  def interpretar_coluna_regras(df: pd.DataFrame,
                                coluna: str, df_cat: pd.DataFrame) -> pd.DataFrame:
      """
      Aplica interpretar_regra_com_categorias em cada linha de uma coluna
      de regras de um DataFrame.

      Parâmetros:
          df                 : DataFrame contendo a coluna de regras
          coluna             : nome da coluna com as regras
          df_cat             : DataFrame contendo as descrições das categorias

      Retorno:
          DataFrame com a coluna substituída pelas regras interpretadas
      """
      df = df.copy()
      df[coluna] = df[coluna].astype(str).str.apply(
          lambda regra: Util.interpretar_regra_com_categorias(regra, df_cat)
          if pd.notna(regra) else regra
      )
      return df 