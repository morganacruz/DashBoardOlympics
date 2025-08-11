import streamlit as st
import pandas as pd
import plotly.express as px

df = pd.read_csv("olympics_dataset.csv")

st.title("Dashboard Olympics – Streamlit + Plotly")


st.sidebar.header("Filtros")
anos = sorted(df["Year"].unique())
ano_selecionado = st.sidebar.slider("Ano", min_value=min(anos), 
                                    max_value=max(anos), 
                                    value=2012, step=4)

paises = df["Team"].unique().tolist()
pais_selecionado = st.sidebar.multiselect("País", paises, default=paises)


df_filtrado = df[(df["Year"] == ano_selecionado) & (df["Team"].isin(pais_selecionado))]

df_agg = df_filtrado.groupby("Team").agg(
    medalhas=("Medal", lambda x: (x != "No medal").sum()),  # Conta só quem ganhou medalha
    atletas=("player_id", "nunique")  # Conta atletas únicos
).reset_index()

with st.container():
    st.subheader("Atletas vs Medalhas")
    fig_disp = px.scatter(
        df_agg,
        x="atletas",
        y="medalhas",
        size="atletas",
        color="Team",
        hover_name="Team",
        log_x=True,
        size_max=60,
        labels={"atletas": "Número de Atletas", "Medalhas": "Número de medalhas"},
        title=f"Atletas vs Medalhas – {ano_selecionado}"
    )
    st.plotly_chart(fig_disp, use_container_width=True)

df_medalhas = df[df["Medal"].notna()]
# Agrupa por ano e país 
medalhas_por_ano = df_medalhas.groupby(["Year", "Team"]).size().reset_index(name="TotalMedals")

df_filt = medalhas_por_ano[medalhas_por_ano['Team'].isin(['United States','China','Argentina', 'France']) ]

with st.container():
    st.subheader("Total de medalhas por ano")
    fig = px.line(
        df_filt,
        x ='Year',
        y = 'TotalMedals',
        labels={"Year": "Anos", "TotalMedals": "Número de medalhas"},
        color = 'Team'
    )
    st.plotly_chart(fig, use_container_width=True)
df_medalhasFiltrada = df[df["Medal"].isin(["Gold", "Silver", "Bronze"])]    
medalhas_por_esporte = df_medalhasFiltrada.groupby(["Sport", "Medal"]).size().reset_index(name="TotalMedals")
ordem_esportes = medalhas_por_esporte.groupby("Sport")["TotalMedals"].sum().sort_values(ascending=False).index
medalhas_por_esporte["Sport"] = pd.Categorical(medalhas_por_esporte["Sport"], categories=ordem_esportes, ordered=True)
df_medSport = medalhas_por_esporte[medalhas_por_esporte['Sport'].isin(['Volleyball','Basketball','Boxing', 'Football']) ]
with st.container():
    st.subheader("Comparação do Esporte vs Medalhas")
    figS = px.bar(
        df_medSport,
        x ='Sport',
        y = 'TotalMedals',
        labels={"Sport": "Esporte", "TotalMedals": "Total de medalhas"},
        color = 'Medal',
        log_y=True,
        barmode="group",
        title=f"Esporte vs Medalhas – {ano_selecionado}"
    )
    figS.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(figS, use_container_width=True)

with st.container():
       
    st.subheader("🗺️ Mapa: Medalhas por países")
    fig_mapa = px.choropleth(
        df_filtrado,
        locations="NOC",
        color="Medal",
        hover_name="Team",
        color_continuous_scale="Viridis",
        labels={"Medal": "Quantidade de Medalhas"},
        title=f"Medalhas por países – {ano_selecionado}"
    )
    st.plotly_chart(fig_mapa, use_container_width=True)



# Tabela com os dados
st.markdown("### 📋 Tabela de Dados Filtrados")
st.dataframe(df_filtrado.reset_index(drop=True))