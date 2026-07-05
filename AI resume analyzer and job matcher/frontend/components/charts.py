import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List


def render_gauge_chart(score: float, title: str = "ATS Score") -> go.Figure:
    """Build a Plotly Gauge chart displaying the ATS/Match score dynamically."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"<b>{title}</b>", 'font': {'size': 16, 'color': '#FFFFFF'}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#FFFFFF"},
            'bar': {'color': "#6C5CE7"},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 2,
            'bordercolor': "rgba(255,255,255,0.1)",
            'steps': [
                {'range': [0, 50], 'color': 'rgba(231, 76, 60, 0.15)'},
                {'range': [50, 75], 'color': 'rgba(241, 196, 15, 0.15)'},
                {'range': [75, 100], 'color': 'rgba(46, 204, 113, 0.15)'}
            ],
            'threshold': {
                'line': {'color': "#2ECC71", 'width': 4},
                'thickness': 0.75,
                'value': 80
            }
        }
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': "#FFFFFF", 'family': "Arial"},
        height=250,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig


def render_radar_chart(metrics: Dict[str, float]) -> go.Figure:
    """Build a radar chart visualizing multi-dimensional scores of the resume."""
    categories = list(metrics.keys())
    values = list(metrics.values())
    
    # Append the first value to the end to close the radar loop
    categories.append(categories[0])
    values.append(values[0])
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        fillcolor='rgba(108, 92, 231, 0.25)',
        line=dict(color='#6C5CE7', width=2),
        name='Resume Profile'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                color="#FFFFFF",
                gridcolor="rgba(255,255,255,0.15)",
                linecolor="rgba(255,255,255,0.15)",
                bgcolor="rgba(0,0,0,0)"
            ),
            angularaxis=dict(
                color="#FFFFFF",
                gridcolor="rgba(255,255,255,0.15)",
                linecolor="rgba(255,255,255,0.15)"
            ),
            bgcolor="rgba(0,0,0,0)"
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': "#FFFFFF"},
        showlegend=False,
        height=300,
        margin=dict(l=40, r=40, t=40, b=40)
    )
    return fig


def render_skills_pie_chart(match_count: int, miss_count: int) -> go.Figure:
    """Render matching vs missing skills count using a Pie/Donut layout."""
    labels = ['Matching Skills', 'Missing Skills']
    values = [match_count, miss_count]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.4,
        marker=dict(colors=['#2ECC71', '#EB5E28']),
        textinfo='value+percent',
        hoverinfo='label+value'
    )])
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': "#FFFFFF"},
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        height=280,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    return fig


def render_keyword_bar_chart(density: Dict[str, float]) -> go.Figure:
    """Render a horizontal bar chart displaying top keyword frequencies."""
    if not density:
        return go.Figure()
        
    # Sort density keywords ascending for y-axis listing from top to bottom
    sorted_keywords = sorted(density.items(), key=lambda x: x[1], reverse=False)
    keywords = [x[0] for x in sorted_keywords]
    values = [x[1] for x in sorted_keywords]
    
    fig = go.Figure(go.Bar(
        x=values,
        y=keywords,
        orientation='h',
        marker=dict(
            color='rgba(108, 92, 231, 0.7)',
            line=dict(color='#6C5CE7', width=1)
        )
    ))
    
    fig.update_layout(
        xaxis=dict(
            title="Density (%)",
            color="#FFFFFF",
            gridcolor="rgba(255,255,255,0.1)",
            linecolor="rgba(255,255,255,0.1)"
        ),
        yaxis=dict(
            color="#FFFFFF",
            gridcolor="rgba(0,0,0,0)",
            linecolor="rgba(255,255,255,0.1)"
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': "#FFFFFF"},
        height=300,
        margin=dict(l=10, r=10, t=10, b=10)
    )
    return fig


def render_comparison_chart(df) -> go.Figure:
    """Compare multiple candidates ATS and Match Scores side-by-side."""
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df['Candidate'],
        y=df['Match Score (%)'],
        name='Match Score (%)',
        marker_color='#6C5CE7'
    ))
    fig.add_trace(go.Bar(
        x=df['Candidate'],
        y=df['ATS Score (/100)'],
        name='ATS Score',
        marker_color='#2ECC71'
    ))
    
    fig.update_layout(
        barmode='group',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': "#FFFFFF"},
        xaxis=dict(color="#FFFFFF", gridcolor="rgba(0,0,0,0)"),
        yaxis=dict(color="#FFFFFF", gridcolor="rgba(255,255,255,0.1)", range=[0, 100]),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        height=320,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    return fig
