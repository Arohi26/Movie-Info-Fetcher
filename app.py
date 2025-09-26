# Libraries
import requests
import pandas as pd
from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px


API_KEY = '91847454'

# Initialize Dash app
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
server = app.server

# Create empty DataFrame to save search history
df_history = pd.DataFrame(columns=['Title','Year','Genre','Director','IMDB_Rating'])

# Layout of the dashboard
app.layout = dbc.Container([
    html.H1("Movie Info Fetcher Dashboard", style={'textAlign':'center'}),
    
    html.Div([
        dcc.Input(id='movie-input', type='text', placeholder='Enter movie title...', style={'width':'60%'}),
        dbc.Button("Fetch Info", id='fetch-button', color='primary', className='ms-2')
    ], style={'textAlign':'center', 'marginBottom':'20px'}),
    
    html.Div(id='movie-output', style={'textAlign':'center', 'marginBottom':'30px'}),
    
    html.H3("Search History"),
    dbc.Table.from_dataframe(df_history, striped=True, bordered=True, hover=True, id='history-table'),
    
    html.H3("IMDB Ratings Distribution"),
    dcc.Graph(id='rating-chart')
], fluid=True)

# Callback to fetch movie info and update table/chart
@app.callback(
    Output('movie-output', 'children'),
    Output('history-table', 'data'),
    Output('rating-chart', 'figure'),
    Input('fetch-button', 'n_clicks'),
    Input('movie-input', 'value'),
)
def fetch_movie(n_clicks, movie_title):
    global df_history
    if not movie_title:
        return "", df_history.to_dict('records'), px.histogram(df_history, x='IMDB_Rating', nbins=10)
    
    # API call
    url = f"http://www.omdbapi.com/?t={movie_title}&apikey={API_KEY}"
    response = requests.get(url)
    data = response.json()
    
    if data['Response'] == 'True':
        movie_info = f"""
        Title: {data.get('Title')} | Year: {data.get('Year')} | 
        Genre: {data.get('Genre')} | Director: {data.get('Director')} | 
        IMDB Rating: {data.get('imdbRating')}
        """
        
        # Save to history
        df_history = pd.concat([df_history, pd.DataFrame([{
            'Title': data.get('Title'),
            'Year': data.get('Year'),
            'Genre': data.get('Genre'),
            'Director': data.get('Director'),
            'IMDB_Rating': float(data.get('imdbRating')) if data.get('imdbRating') != 'N/A' else None
        }])], ignore_index=True)
        
        # Save to Excel
        df_history.to_excel('movie_history.xlsx', index=False)
        
        # Update chart
        fig = px.histogram(df_history, x='IMDB_Rating', nbins=10, title='IMDB Ratings Distribution', color_discrete_sequence=['skyblue'])
        
        return movie_info, df_history.to_dict('records'), fig
    else:
        return f"Movie '{movie_title}' not found!", df_history.to_dict('records'), px.histogram(df_history, x='IMDB_Rating', nbins=10)

# Run app
if __name__ == "__main__":
    app.run(debug=True)
