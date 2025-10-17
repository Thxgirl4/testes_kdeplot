# funcionou apos tratar os dados de populacao, 
# fazer o merge entre as tabelas, 
# transformar em GeoDataFrame e usar weights no kdeplot
import geoplot as gplt
import geoplot.crs as gcrs
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

rs_area = pd.read_csv('territorio.csv', encoding='windows-1252', sep=',', skiprows=1, decimal=',', usecols=['Município','latitude', 'longitude', 'ibge'])


rs_populacao = pd.read_csv(
    'populacao_rs.csv',
    encoding='windows-1252',
    sep=',',
    skiprows=1,
    decimal=',',
    usecols=['ibge', 'Especial Censo 2022/População/Total 2022 (pessoas)']
)

# Renomeia a coluna e converte para tipo numérico, removendo os pontos de milhar.
rs_populacao = rs_populacao.rename(columns={'Especial Censo 2022/População/Total 2022 (pessoas)': 'populacao'})
rs_populacao['populacao'] = rs_populacao['populacao'].str.replace('.', '', regex=False).astype(int)


rs = gpd.read_file('rs_municipios.gpkg')

# dissolve() - agrega geometrias em uma unica geometria, funde em um unico poligono
rs_union = rs.dissolve()


# junta os dados de territorio e populacao, a coluna ibge é a chave 
df_completo = pd.merge(rs_area, rs_populacao, on='ibge')


# converte o DataFrame para GeoDataFrame
df = gpd.GeoDataFrame(
        df_completo,
        geometry=gpd.points_from_xy(df_completo['longitude'], df_completo['latitude']),
        crs=rs.crs
)


fig, ax = plt.subplots(figsize=(10, 10), subplot_kw={'projection': gcrs.PlateCarree()})


gplt.kdeplot(df,
             cmap='Reds',
             shade=True,
             clip=rs_union,
             weights=df['populacao'], # << Pondera a densidade pela população
             ax=ax,
             zorder=1) 



gplt.polyplot(rs, edgecolor="black", facecolor="none", zorder=2, ax=ax)

plt.show()