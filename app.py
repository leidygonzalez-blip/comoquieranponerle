# import pyodbc 
from flask import Flask, jsonify, render_template
import pandas as pd
import numpy as np
import requests


app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/leer-datos', methods=['GET'])
def leerdatos():
    return render_template('leer-datos.html')

@app.route('/Datos', methods=['GET'])
def mi_primer_api():
    return jsonify({"mensaje": "¡Hello! this is my first API with Flask."})

@app.route('/pizzerias', methods=['GET'])
def get_all_pizzerias():
    try:
        # Leer el archivo CSV
        df = pd.read_csv('dw.csv')  # Cambia por el nombre de tu archivo
        
        # Convertir a JSON
        resultado = df.to_dict(orient='records')
        
        return jsonify({
            'success': True,
            'cantidad': len(resultado),
            'data': resultado
        })
    
    except FileNotFoundError:
        return jsonify({
            'success': False,
            'error': 'Archivo CSV no encontrado'
        }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

#### CSV
def cargar_dataframe():
    df = pd.read_csv('dw.csv')
    return df

# ✅ API para DataTable
@app.route('/api/datos')
def api_datos():
    df = cargar_dataframe()
    return jsonify({"data": df.to_dict(orient='records')})

#
SUPABASE_URL = "https://xaexsfqmrrneljygrnqy.supabase.co/rest/v1/pizzas?select=*"
SUPABASE_KEY = "sb_publishable_qsx7UaJcFxj8qEkaF1uE-g_grB2gU_A"

@app.route('/api/supabase-pizzerias', methods=['GET'])
def supabase_pizzerias():

    try:

        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}"
        }

        response = requests.get(
            SUPABASE_URL,
            headers=headers
        )

        data = response.json()

        return jsonify({
            "success": True,
            "cantidad": len(data),
            "data": data
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500



# ✅ API para Chart.js (conteo por ciudad)
@app.route('/api/grafica/ciudades')
def api_grafica_ciudades():
    df = cargar_dataframe()

    conteo = (
        df.groupby('ciudad')
          .size()
          .reset_index(name='cantidad')
    )

    return jsonify({
        "labels": conteo['ciudad'].tolist(),
        "data": conteo['cantidad'].tolist()
    })

# ✅ NUEVO ENDPOINT: API para los Score Cards (Estadísticas)
@app.route('/api/stats')
def api_stats():
    try:
        df = cargar_dataframe()
        
        # Calcular estadísticas
        total_tiendas = len(df)
        calificacion_promedio = round(df['calificacion'].mean(), 1)
        ciudades_unicas = df['ciudad'].nunique()
        mejor_calificacion = df['calificacion'].max()
        
        # También podemos agregar la peor calificación opcionalmente
        peor_calificacion = df['calificacion'].min()
        
        return jsonify({
            'success': True,
            'total_tiendas': total_tiendas,
            'calificacion_promedio': calificacion_promedio,
            'ciudades_unicas': ciudades_unicas,
            'mejor_calificacion': mejor_calificacion,
            'peor_calificacion': peor_calificacion
        })
    
    except FileNotFoundError:
        return jsonify({
            'success': False,
            'error': 'Archivo CSV no encontrado'
        }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ✅ OPCIÓN EXTRA: Endpoint que devuelve todo junto (datos + gráfica + stats) para una sola llamada
@app.route('/api/dashboard')
def api_dashboard():
    try:
        df = cargar_dataframe()
        
        # Datos para la tabla
        datos_tabla = df.to_dict(orient='records')
        
        # Datos para la gráfica
        conteo = df.groupby('ciudad').size().reset_index(name='cantidad')
        labels_grafica = conteo['ciudad'].tolist()
        data_grafica = conteo['cantidad'].tolist()
        
        # Datos para stats
        total_tiendas = len(df)
        calificacion_promedio = round(df['calificacion'].mean(), 1)
        ciudades_unicas = df['ciudad'].nunique()
        mejor_calificacion = df['calificacion'].max()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_tiendas': total_tiendas,
                'calificacion_promedio': calificacion_promedio,
                'ciudades_unicas': ciudades_unicas,
                'mejor_calificacion': mejor_calificacion
            },
            'tabla': datos_tabla,
            'grafica': {
                'labels': labels_grafica,
                'data': data_grafica
            }
        })
    
    except FileNotFoundError:
        return jsonify({
            'success': False,
            'error': 'Archivo CSV no encontrado'
        }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)