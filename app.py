import streamlit as st
import sympy as sp
import numpy as np
import plotly.graph_objects as go

# تنظیمات صفحه
st.set_page_config(page_title="Differential Equation Solver", layout="wide")

st.title("🧮 Differential Equation Solver & Study Companion")
st.write("Solve ODEs step-by-step and visualize the family of solutions.")

# تعریف متغیرهای نمادین ریاضی
x = sp.Symbol('x')
y = sp.Function('y')(x)

# ورودی کاربر برای معادله دیفرانسیل
st.header("1. Input Equation")
st.write("Example: Enter `y - x` for the equation:  $$y' = y - x$$")
eq_input = st.text_input("Enter the right-hand side of dy/dx = ", value="y - x")

# تلاش برای حل معادله
try:
    # تبدیل ورودی متنی کاربر به عبارت ریاضی SymPy
    rhs_expr = sp.parse_expr(eq_input, local_dict={'x': x, 'y': y})
    
    # ساخت معادله دیفرانسیل dy/dx - rhs = 0
    ode_eq = sp.Eq(y.diff(x), rhs_expr)
    
    st.latex(r"\text{Solving: } \frac{dy}{dx} = " + sp.latex(rhs_expr))
    
    # حل عمومی معادله با SymPy
    solution = sp.dsolve(ode_eq, y)
    
    st.subheader("2. General Solution")
    st.latex(sp.latex(solution))
    
    # بخش راهنما و حل گام‌به‌گام (تاشو)
    with st.expander("Show Step-by-Step Explanation"):
        st.write("Here is the logic applied to find this solution:")
        st.write("1. We write the equation in standard form: $$y' - f(x, y) = 0$$")
        st.write(f"2. In this case, the right side is: $${sp.latex(rhs_expr)}$$")
        st.write("3. Applying integration techniques for the identified type of ODE leads to the general solution shown above.")
        st.write("Note: $C_1$ represents the arbitrary integration constant.")

    # ------------------ بخش رسم نمودار (با اصلاح ارور) ------------------
    st.header("3. Interactive Visualization")
    
    try:
        # ساخت بازه برای محور X (اعداد واقعی خالص)
        x_vals = np.linspace(-3, 3, 200)
        fig = go.Figure()
        
        # مقدار دهی به ثابت C1 برای رسم خانواده جواب‌ها
        C1_sym = sp.Symbol('C1')
        
        # مقادیری که می‌خواهیم به جای C1 قرار دهیم
        c_values = [-2, -1, 0, 1, 2]
        
        for c_val in c_values:
            # جایگذاری مقدار عددی به جای C1 در جواب
            sol_particular = solution.rhs.subs(C1_sym, c_val)
            
            # تبدیل عبارت SymPy به یک تابع عددی پایتون
            # استفاده از float در ماژول‌ها برای جلوگیری از انتقال اشیاء SymPy به خروجی نهایی
            y_func = sp.lambdify(x, sol_particular, modules=["numpy", "math"])
            
            # محاسبه مقادیر Y
            y_vals_raw = y_func(x_vals)
            
            # تبدیل مطمئن و صریح مقادیر به لیست عددی float پایتون برای جلوگیری از خطای Serializability
            y_vals = []
            for val in y_vals_raw:
                try:
                    # تبدیل هر داده به نوع اعشاری استاندارد
                    y_vals.append(float(val))
                except:
                    # در صورت برخورد با مقادیر مختلط یا غیرعددی، مقدار NaN می‌گذاریم
                    y_vals.append(float('nan'))
            
            # اضافه کردن خط به نمودار
            fig.add_trace(go.Scatter(
                x=list(x_vals), 
                y=y_vals, 
                mode='lines', 
                name=f"C1 = {c_val}"
            ))
            
        fig.update_layout(
            title="Family of Solutions (for different values of C1)",
            xaxis_title="x",
            yaxis_title="y(x)",
            hovermode="x unified"
        )
        
        # استفاده از استاندارد جدید Streamlit به جای use_container_width
        st.plotly_chart(fig, width="stretch")
        
    except Exception as plot_err:
        st.warning("Visualization is not available for this equation type yet.")
        st.info("The symbolic solution above is correct, but rendering a 2D plot encountered an issue. Standard functions like linear or separable equations plot best.")
        
except Exception as main_err:
    st.error("Error parsing or solving the equation. Please check the syntax.")
    st.error(f"Error details: {main_err}")
