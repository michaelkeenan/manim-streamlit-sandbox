import streamlit as st
from manim import *
import subprocess
import sys
import pathlib
import os
import tempfile
import numpy as np

st.set_page_config(page_title="Manim Sandbox", layout="wide")
st.title("🎬 Manim Sandbox with LaTeX Support")

# Clone the manim-scripts repo if needed
if not os.path.exists('manim-scripts'):
    with st.spinner("Setting up manim-scripts..."):
        subprocess.run(['git', 'clone', '-q', 'https://github.com/alexaltair/manim-scripts.git'])
        st.success("Setup complete!")

# Add to path
sys.path.append(str(pathlib.Path("manim-scripts/draft_optimization_sequence")))

# Configuration
config.media_width = "75%"
config.verbosity = "WARNING"
config.pixel_height = 580

# Your default code
default_code = """from optimization_config import *

class UniformProb(Scene):
    def construct(self):
        x_axis_font_size = 33
        ax = Axes(
            x_range=[-0.5, 4.5],
            y_range=[0, 0.8],
            x_axis_config={
                "include_numbers": True,
                "font_size": x_axis_font_size,
            }
        )
        def lognormal(x, mu=0.0, sigma=1.0):
            # This is a base 10 log but it's just an arbitrary probability distribution
            return np.exp(-(np.log(x) - mu)**2 / (2 * sigma**2)) / (x * sigma * np.sqrt(2 * np.pi))
        lognormal_curve = ax.plot(lambda x: lognormal(x), x_range=[0.01, 4.5], color=DARK_BLUE)
        lognormal_label = Tex('$p(x)$', color=lognormal_curve.color).shift(2*LEFT + 1.2*UP)
        uniform_dist = ax.plot(lambda x: 0.25, x_range=[0, 4], color=MEDIUM_BLUE)
        uniform_label = Tex('$p_u(x)$', color=uniform_dist.color).next_to(uniform_dist)
        intersection_x = 1.48
        intersection_point = [intersection_x, 0.25, 0]
        intersection_line = Line(
            start=ax.c2p(*intersection_point),
            end=ax.c2p(intersection_x, -0.07, 0),
        )
        intersection_label = Tex(f'$x = {intersection_x}$', font_size=x_axis_font_size).next_to(intersection_line, 1*DOWN)
        self.add(
            ax,
            lognormal_curve,
            lognormal_label,
            uniform_dist,
            uniform_label,
            intersection_line,
            intersection_label,
        )
"""

# Code editor
code = st.text_area("Enter your Manim code:", value=default_code, height=400)

# Render button
if st.button("🎥 Render Scene", type="primary"):
    with st.spinner("Rendering..."):
        try:
            # Create a temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                # Write imports and code
                f.write("from manim import *\n")
                f.write("import numpy as np\n")
                f.write("import sys\n")
                f.write("import pathlib\n")
                f.write("sys.path.append(str(pathlib.Path('manim-scripts/draft_optimization_sequence')))\n")
                f.write(code)
                temp_filename = f.name

            # Run manim
            scene_name = "UniformProb"  # Extract this from the code if needed
            cmd = ["manim", "-ql", "--format=png", temp_filename, scene_name]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                # Find the output
                output_dir = pathlib.Path("media/images")
                if output_dir.exists():
                    # Get the most recent image
                    images = list(output_dir.rglob("*.png"))
                    if images:
                        latest_image = max(images, key=os.path.getctime)
                        st.image(str(latest_image))

                        # Download button
                        with open(latest_image, "rb") as img:
                            st.download_button(
                                "📥 Download Image",
                                img.read(),
                                file_name="manim_output.png",
                                mime="image/png"
                            )
                    else:
                        st.error("No output image found")
            else:
                st.error(f"Manim error:\n{result.stderr}")

            # Cleanup
            os.unlink(temp_filename)

        except Exception as e:
            st.error(f"Error: {str(e)}")
            if 'temp_filename' in locals():
                os.unlink(temp_filename)

# Instructions
with st.expander("ℹ️ Instructions"):
    st.markdown("""
    1. Edit the Manim code in the text area above
    2. Click "Render Scene" to generate the image
    3. Download the result using the download button

    **Note**: LaTeX is supported! Use `Tex()` or `MathTex()` for mathematical expressions.
    """)
