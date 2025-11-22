import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output

GAMMA_DEFAULT = 0.8
GAMMA_MIN = 0.0
GAMMA_MAX = 2.0
GAMMA_STEP = 0.05
GRID_STEP = 0.1
X_MIN, X_MAX = -6.0, 6.0
Y_MIN, Y_MAX = -6.0, 6.0

def strategic_score(X, Y, gamma=0.8):
    x = X / 6.0
    y = Y / 6.0
    S = (x + y) / 2.0
    P = (S + 1.0) / 2.0
    F = np.exp(-gamma * (x**2 + y**2))
    Z = 100.0 * P * F
    return Z

def determine_strategy(X, Y):
    if X >= 0 and Y >= 0:
        strategy = "Aggressive"
        strategy_persian = "تهاجمی"
        quadrant = 1
    elif X < 0 and Y >= 0:
        strategy = "Conservative"
        strategy_persian = "محافظه‌کارانه"
        quadrant = 2
    elif X < 0 and Y < 0:
        strategy = "Defensive"
        strategy_persian = "دفاعی"
        quadrant = 3
    else:  # X >= 0 and Y < 0
        strategy = "Competitive"
        strategy_persian = "رقابتی"
        quadrant = 4
    
    return strategy, strategy_persian, quadrant

print("در حال ایجاد شبکه‌ی نقاط...")
X_grid = np.arange(X_MIN, X_MAX + GRID_STEP, GRID_STEP)
Y_grid = np.arange(Y_MIN, Y_MAX + GRID_STEP, GRID_STEP)
X_mesh, Y_mesh = np.meshgrid(X_grid, Y_grid)

print(f"شبکه ایجاد شد: {X_mesh.shape[0]} × {X_mesh.shape[1]} نقطه")

def create_figures(gamma, x_point=None, y_point=None):
    Z_mesh = strategic_score(X_mesh, Y_mesh, gamma=gamma)
    z_point = None
    if x_point is not None and y_point is not None:
        x_point = max(X_MIN, min(X_MAX, x_point))
        y_point = max(Y_MIN, min(Y_MAX, y_point))
        z_point = strategic_score(x_point, y_point, gamma=gamma)
    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{'type': 'surface'}, {'type': 'contour'}]],
        subplot_titles=('نمودار سطحی سه‌بعدی', 'نمودار کانتور دو‌بعدی'),
        horizontal_spacing=0.1
    )
    
    # ============================================================================
    # نمودار سطحی سه‌بعدی
    # ============================================================================
    
    surface = go.Surface(
        x=X_mesh,
        y=Y_mesh,
        z=Z_mesh,
        colorscale='Viridis',
        showscale=True,
        colorbar=dict(title="امتیاز استراتژیک Z", x=0.45),
        hovertemplate=(
            '<b>X</b>: %{x:.2f}<br>'
            '<b>Y</b>: %{y:.2f}<br>'
            '<b>Z</b>: %{z:.2f}<br>'
            '<b>Gamma</b>: ' + f'{gamma:.2f}' + '<br>'
            '<extra></extra>'
        )
    )
    
    fig.add_trace(surface, row=1, col=1)
    
    if x_point is not None and y_point is not None and z_point is not None:
        point_3d = go.Scatter3d(
            x=[x_point],
            y=[y_point],
            z=[z_point],
            mode='markers',
            marker=dict(
                size=10,
                color='red',
                symbol='circle',
                line=dict(color='darkred', width=2)
            ),
            name='نقطه انتخابی',
            hovertemplate=(
                '<b>نقطه انتخابی</b><br>'
                '<b>X</b>: ' + f'{x_point:.2f}' + '<br>'
                '<b>Y</b>: ' + f'{y_point:.2f}' + '<br>'
                '<b>Z</b>: ' + f'{z_point:.2f}' + '<br>'
                '<b>Gamma</b>: ' + f'{gamma:.2f}' + '<br>'
                '<extra></extra>'
            ),
            showlegend=False
        )
        fig.add_trace(point_3d, row=1, col=1)
    
    fig.update_layout(
        scene=dict(
            xaxis=dict(
                title='X (جذابیت صنعت و فشار رقابتی)',
                range=[X_MIN, X_MAX]
            ),
            yaxis=dict(
                title='Y (قدرت مالی و ناپایداری محیطی)',
                range=[Y_MIN, Y_MAX]
            ),
            zaxis=dict(
                title='امتیاز استراتژیک Z',
                range=[0, Z_mesh.max() * 1.1]
            ),
            aspectmode='cube',
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.2)
            )
        )
    )
    
    contour = go.Contour(
        x=X_grid,
        y=Y_grid,
        z=Z_mesh,
        colorscale='Viridis',
        showscale=True,
        colorbar=dict(title="امتیاز استراتژیک Z", x=1.02),
        contours=dict(
            showlines=True,
            showlabels=True,
            labelfont=dict(size=10)
        ),
        hovertemplate=(
            '<b>X</b>: %{x:.2f}<br>'
            '<b>Y</b>: %{y:.2f}<br>'
            '<b>Z</b>: %{z:.2f}<br>'
            '<b>Gamma</b>: ' + f'{gamma:.2f}' + '<br>'
            '<extra></extra>'
        )
    )
    
    fig.add_trace(contour, row=1, col=2)
    
    line_x = go.Scatter(
        x=[0, 0],
        y=[Y_MIN, Y_MAX],
        mode='lines',
        line=dict(color='black', width=2, dash='dash'),
        showlegend=False,
        hoverinfo='skip'
    )
    fig.add_trace(line_x, row=1, col=2)
    
    line_y = go.Scatter(
        x=[X_MIN, X_MAX],
        y=[0, 0],
        mode='lines',
        line=dict(color='black', width=2, dash='dash'),
        showlegend=False,
        hoverinfo='skip'
    )
    fig.add_trace(line_y, row=1, col=2)
    
    fig.add_annotation(
        x=3, y=3,
        text="تهاجمی<br>(Aggressive)",
        showarrow=False,
        font=dict(size=14, color='darkgreen', family='Arial'),
        bgcolor='rgba(255,255,255,0.7)',
        bordercolor='darkgreen',
        borderwidth=2,
        row=1, col=2
    )
    
    fig.add_annotation(
        x=-3, y=3,
        text="محافظه‌کارانه<br>(Conservative)",
        showarrow=False,
        font=dict(size=14, color='darkblue', family='Arial'),
        bgcolor='rgba(255,255,255,0.7)',
        bordercolor='darkblue',
        borderwidth=2,
        row=1, col=2
    )
    
    fig.add_annotation(
        x=-3, y=-3,
        text="دفاعی<br>(Defensive)",
        showarrow=False,
        font=dict(size=14, color='darkred', family='Arial'),
        bgcolor='rgba(255,255,255,0.7)',
        bordercolor='darkred',
        borderwidth=2,
        row=1, col=2
    )
    
    fig.add_annotation(
        x=3, y=-3,
        text="رقابتی<br>(Competitive)",
        showarrow=False,
        font=dict(size=14, color='darkorange', family='Arial'),
        bgcolor='rgba(255,255,255,0.7)',
        bordercolor='darkorange',
        borderwidth=2,
        row=1, col=2
    )
    
    if x_point is not None and y_point is not None and z_point is not None:
        point_2d = go.Scatter(
            x=[x_point],
            y=[y_point],
            mode='markers',
            marker=dict(
                size=12,
                color='red',
                symbol='circle',
                line=dict(color='darkred', width=2)
            ),
            name='نقطه انتخابی',
            hovertemplate=(
                '<b>نقطه انتخابی</b><br>'
                '<b>X</b>: ' + f'{x_point:.2f}' + '<br>'
                '<b>Y</b>: ' + f'{y_point:.2f}' + '<br>'
                '<b>Z</b>: ' + f'{z_point:.2f}' + '<br>'
                '<b>Gamma</b>: ' + f'{gamma:.2f}' + '<br>'
                '<extra></extra>'
            ),
            showlegend=False
        )
        fig.add_trace(point_2d, row=1, col=2)
    
    fig.update_xaxes(
        title_text='X (جذابیت صنعت و فشار رقابتی)',
        range=[X_MIN, X_MAX],
        row=1, col=2
    )
    
    fig.update_yaxes(
        title_text='Y (قدرت مالی و ناپایداری محیطی)',
        range=[Y_MIN, Y_MAX],
        row=1, col=2
    )
    
    fig.update_layout(
        title=dict(
            text=f'ماتریس استراتژیک SPACE - Gamma = {gamma:.2f}',
            x=0.5,
            font=dict(size=18)
        ),
        width=1400,
        height=700,
        font=dict(family="Arial, sans-serif", size=12)
    )
    
    return fig, z_point

print("در حال راه‌اندازی dashboard تعاملی...")

app = dash.Dash(__name__)

app.layout = html.Div([
    html.Div([
        html.H1(
            "ماتریس استراتژیک SPACE - تجسم تعاملی",
            style={
                'textAlign': 'center',
                'marginBottom': '20px',
                'fontFamily': 'Arial, sans-serif'
            }
        ),
        html.Div([
            html.Label(
                f'پارامتر Gamma (جریمه‌ی شعاعی): ',
                id='gamma-label',
                style={
                    'fontSize': '16px',
                    'fontWeight': 'bold',
                    'marginRight': '15px',
                    'display': 'inline-block',
                    'minWidth': '250px'
                }
            ),
            dcc.Slider(
                id='gamma-slider',
                min=GAMMA_MIN,
                max=GAMMA_MAX,
                step=GAMMA_STEP,
                value=GAMMA_DEFAULT,
                marks={
                    i: {'label': f'{i:.1f}', 'style': {'fontSize': '12px'}}
                    for i in np.arange(GAMMA_MIN, GAMMA_MAX + 0.1, 0.5)
                },
                tooltip={"placement": "bottom", "always_visible": True},
                updatemode='drag'
            ),
        ], style={
            'padding': '20px',
            'backgroundColor': '#f0f0f0',
            'borderRadius': '10px',
            'marginBottom': '20px',
            'marginLeft': 'auto',
            'marginRight': 'auto',
            'maxWidth': '800px'
        }),
        html.Div(id='gamma-value-display', style={
            'textAlign': 'center',
            'fontSize': '14px',
            'color': '#666',
            'marginBottom': '10px'
        }),
    ], style={'marginBottom': '30px'}),
    
    # بخش ورودی مختصات نقطه
    html.Div([
        html.H3(
            "نقطه انتخابی",
            style={
                'textAlign': 'center',
                'marginBottom': '15px',
                'fontFamily': 'Arial, sans-serif',
                'fontSize': '18px'
            }
        ),
        html.Div([
            html.Div([
                html.Label(
                    'مختصات X: ',
                    style={
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'marginRight': '10px',
                        'display': 'inline-block',
                        'width': '120px'
                    }
                ),
                dcc.Input(
                    id='x-input',
                    type='number',
                    value=0.0,
                    min=X_MIN,
                    max=X_MAX,
                    step=0.1,
                    style={
                        'width': '100px',
                        'padding': '5px',
                        'fontSize': '14px',
                        'marginRight': '20px'
                    }
                ),
            ], style={'display': 'inline-block', 'marginRight': '30px'}),
            html.Div([
                html.Label(
                    'مختصات Y: ',
                    style={
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'marginRight': '10px',
                        'display': 'inline-block',
                        'width': '120px'
                    }
                ),
                dcc.Input(
                    id='y-input',
                    type='number',
                    value=0.0,
                    min=Y_MIN,
                    max=Y_MAX,
                    step=0.1,
                    style={
                        'width': '100px',
                        'padding': '5px',
                        'fontSize': '14px',
                        'marginRight': '20px'
                    }
                ),
            ], style={'display': 'inline-block'}),
        ], style={
            'textAlign': 'center',
            'marginBottom': '15px'
        }),
        html.Div(id='z-value-display', style={
            'textAlign': 'center',
            'fontSize': '20px',
            'fontWeight': 'bold',
            'color': '#d32f2f',
            'padding': '10px',
            'backgroundColor': '#fff3e0',
            'borderRadius': '5px',
            'marginTop': '10px'
        }),
        html.Div(id='strategy-display', style={
            'textAlign': 'center',
            'fontSize': '18px',
            'fontWeight': 'bold',
            'color': '#1976d2',
            'padding': '10px',
            'backgroundColor': '#e1f5fe',
            'borderRadius': '5px',
            'marginTop': '10px'
        }),
    ], style={
        'padding': '20px',
        'backgroundColor': '#e3f2fd',
        'borderRadius': '10px',
        'marginBottom': '20px',
        'marginLeft': 'auto',
        'marginRight': 'auto',
        'maxWidth': '600px'
    }),
    
    dcc.Graph(id='strategic-matrix-plot', style={'height': '700px'})
])

@app.callback(
    [Output('strategic-matrix-plot', 'figure'),
     Output('gamma-value-display', 'children'),
     Output('z-value-display', 'children'),
     Output('strategy-display', 'children')],
    [Input('gamma-slider', 'value'),
     Input('x-input', 'value'),
     Input('y-input', 'value')]
)
def update_plots(gamma, x_input, y_input):
    """
    به‌روزرسانی نمودارها هنگام تغییر gamma یا مختصات نقطه
    """
    # بررسی و اعتبارسنجی ورودی‌ها
    if x_input is None:
        x_input = 0.0
    if y_input is None:
        y_input = 0.0
    
    # محدود کردن به بازه معتبر
    x_input = max(X_MIN, min(X_MAX, float(x_input)))
    y_input = max(Y_MIN, min(Y_MAX, float(y_input)))
    
    # ایجاد نمودارها با نقطه انتخابی
    fig, z_point = create_figures(gamma, x_input, y_input)
    
    # متن اطلاعات gamma
    info_text = f'مقدار فعلی Gamma: {gamma:.2f} | '
    info_text += f'محدوده: [{GAMMA_MIN:.1f}, {GAMMA_MAX:.1f}] | '
    info_text += f'گام: {GAMMA_STEP:.2f}'
    
    # متن نمایش مقدار Z
    if z_point is not None:
        z_text = f'امتیاز استراتژیک Z برای نقطه ({x_input:.2f}, {y_input:.2f}): {z_point:.2f}'
    else:
        z_text = 'لطفاً مختصات X و Y را وارد کنید'
    
    # تعیین استراتژی
    strategy, strategy_persian, quadrant = determine_strategy(x_input, y_input)
    
    # رنگ‌بندی بر اساس استراتژی
    strategy_colors = {
        "Aggressive": "#2e7d32",      # سبز تیره
        "Conservative": "#1565c0",   # آبی تیره
        "Defensive": "#c62828",      # قرمز تیره
        "Competitive": "#ef6c00"     # نارنجی تیره
    }
    
    strategy_text = f'استراتژی: {strategy_persian} ({strategy}) - ربع {quadrant}'
    
    return fig, info_text, z_text, strategy_text

# ============================================================================
# اجرای برنامه
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("✓ Dashboard آماده است!")
    print("="*60)
    print(f"✓ مقدار پیش‌فرض gamma = {GAMMA_DEFAULT}")
    print(f"✓ محدوده‌ی gamma: [{GAMMA_MIN}, {GAMMA_MAX}]")
    print(f"✓ دقت شبکه = {GRID_STEP}")
    print("\nدر حال باز کردن dashboard در مرورگر...")
    print("برای توقف، Ctrl+C را فشار دهید.\n")
    print("="*60 + "\n")
    
    app.run(debug=False, port=8050)
