import pandas as pd
from constantes import Constantes


class Carregamento:

    def carregar_dataset_pense():
        return pd.read_csv(Constantes.ENDERECO_PENSE_DATASET, sep=",")

    def carregar_microdados_pense():
        return pd.read_excel(Constantes.ENDERECO_PENSE_MICRODADOS)
