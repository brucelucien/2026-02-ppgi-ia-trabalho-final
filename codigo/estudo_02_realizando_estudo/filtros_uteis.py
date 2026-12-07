class FiltrosUteis:

    def filtrar_somente_maiores_do_que_13_anos_matriculados_que_frequentam_a_escola(df):
        ESTA_MATRICULADO_E_FREQUENTA_A_ESCOLA = 1
        ADOLESCENTES_COM_MENOS_DO_QUE_13_ANOS = 1
        df = df[
            (df["IND_EXPANSAO"] == ESTA_MATRICULADO_E_FREQUENTA_A_ESCOLA)
            & (df["IDADE_AGREG"] != ADOLESCENTES_COM_MENOS_DO_QUE_13_ANOS)
        ]
        return df
