import pandas as pd

class LimpezaDados:
    CODIGO_SALTO = -1
    CODIGO_DESISTENCIA = -2
    CODIGOS_SEM_RESPOSTA = [-9, -99]

    # filtra dataset por idade e limpa registros inúteis
    @staticmethod
    def filtra_dataset(df):
        df = df[(df['IND_EXPANSAO'] == 1) & (df["IDADE_AGREG"] != 1)]
        print(f"Total de registros antes exclusão: {len(df)}")
        df = LimpezaDados.elimina_registros_inuteis(df)
        print(  f"Total de registros após a limpeza: {len(df)}")
        return df

    @staticmethod
    def todos_invalidos(df, colunas, valores_invalidos=[-1, -9, -2]):
        """Retorna uma Series booleana: True se TODAS as colunas da linha têm valor em VALORES_INVALIDOS."""
        return df[colunas].isin(valores_invalidos).all(axis=1)

    @staticmethod
    def elimina_registros_inuteis(df):
    
        # Grupos de variáveis
        grupo_b12 = ["B12003","B12004", "B12005", "B12006", "B12007", "B12008", "B12009"]
        grupo_b05 = ["B05002A", "B05003A", "B05007A", "B05009A", "B05004A", "B05005A", "B05011"]
        #grupo_b06 = ["B06001A", "B06002A", "B06003B", "B06004A", "B06009"]
        # Condições por grupo
        cond_b12 = LimpezaDados.todos_invalidos(df, grupo_b12)
        cond_b05 = LimpezaDados.todos_invalidos(df, grupo_b05)
       # cond_b06 = LimpezaDados.todos_invalidos(df, grupo_b06)

        # Critério 1: B12 E B05
        mask_remover = cond_b12 & cond_b05

        # Critério 2: B12 E B06
       # criterio_2 = cond_b12 & cond_b06

        # Registros que atendem a pelo menos 1 dos critérios
        #mask_remover = criterio_1 | criterio_2

        # Exibe a quantidade de registros que atendem aos critérios
        print(f"Registros que não atendem ao critério 1 (SM): {cond_b12.sum()}")
        print(f"Registros que não atendem ao critério 2 (ÁLcool): {cond_b05.sum()}")
        print(f"Registros que atendem as 2 critério (serão removidos): {mask_remover.sum()}")

        # Remove os registros
        df = df[~mask_remover].reset_index(drop=True)

        print(f"Total de registros restantes no DataFrame: {len(df)}")
        return df



    def preparar_categoricas(df, cols, agrupar_ausentes=True):
        colunas_tratadas = {}
        for c in cols:
            s = pd.to_numeric(df[c], errors="coerce")
            novo = s.astype("Int64").astype(str)

            novo = novo.mask(s == LimpezaDados.CODIGO_SALTO, "SALTO")

            if agrupar_ausentes:
                ausentes = [LimpezaDados.CODIGO_DESISTENCIA] + LimpezaDados.CODIGOS_SEM_RESPOSTA
                novo = novo.mask(s.isin(ausentes), "SEM_INFO")
            else:
                novo = novo.mask(s == LimpezaDados.CODIGO_DESISTENCIA, "DESISTENCIA")
                novo = novo.mask(s.isin(LimpezaDados.CODIGOS_SEM_RESPOSTA), "SEM_RESPOSTA")

            novo = novo.mask(s.isna(), "SEM_INFO")   # NaN reais
            colunas_tratadas[c] = novo           
        return pd.concat(colunas_tratadas, axis=1)
#print(f"Total de registros inicial: {len(df_dados)}")
#df_dados = elimina_registros_inuteis(df_dados)
#print(  f"Total de registros após a limpeza: {len(df_dados)}")

