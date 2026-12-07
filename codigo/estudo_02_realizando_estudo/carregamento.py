import pandas as pd
from constantes import Constantes
from filtros_uteis import FiltrosUteis


class Carregamento:

    def carregar_dataset_pense_brutos():
        return pd.read_csv(Constantes.ENDERECO_PENSE_DATASET, sep=",")

    def carregar_dataset_pense_filtrados():
        df = pd.read_csv(Constantes.ENDERECO_PENSE_DATASET, sep=",")
        return FiltrosUteis.filtrar_somente_maiores_do_que_13_anos_matriculados_que_frequentam_a_escola(
            df
        )

    def carregar_microdados_pense():
        return pd.read_excel(Constantes.ENDERECO_PENSE_MICRODADOS)

    def carregar_variaveis_categorias():
        df = pd.read_csv(
            Constantes.ENDERECO_TABELA_DESCRICAO_CATEORIAS, header=0, sep=";"
        )
        return df[df["CONSIDERAR_COMO_VARIAVEL_CATEGORICA"] == True]

    def carregar_variaveis_detalhamento():
        return pd.read_csv(
            Constantes.ENDERECO_TABELA_DESCRICAO_VARIAVEIS, header=0, sep=";"
        )

    def carregar_dataset_pense_convertido():
        return pd.read_csv(
            Constantes.ENDERECO_PENSE_DATASET_CONVERTIDO_PARA_COMPONENTES_POR_TEMA,
            header=0,
            sep=";",
        )

    def carregar_componentes_variancia():
        return pd.read_csv(
            Constantes.ENDERECO_TABELA_COMPONENTES_ANALISE,
            header=0,
            sep=";",
        )
