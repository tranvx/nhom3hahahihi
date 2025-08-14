from ipywidgets import interact, IntSlider, FloatSlider, FileUpload, VBox, HBox
import matplotlib.pyplot as plt
from PIL import Image
import io
import numpy as np
import skfuzzy as fuzz

# ===== Membership Function =====
def triangular_membership(x, low, mid, high):
    return fuzz.trimf(x, [low, mid, high])

# Miền giá trị cho 5 input
x_traffic = np.arange(0, 11, 0.1)
x_distance = np.arange(0, 21, 0.1)
x_weather = np.arange(0, 11, 0.1)
x_order_time = np.arange(0, 21, 0.1)
x_fatigue = np.arange(0, 11, 0.1)

# Miền giá trị cho 3 output
x_bonus = np.arange(0, 11, 0.1)          # 0 → 10 (x1k VNĐ)
x_delivery = np.arange(0, 31, 0.1)       # 0 → 30 phút
x_rating = np.arange(0, 5.1, 0.1)        # 0 → 5 sao

# Membership functions for inputs
traffic_mf = [
    triangular_membership(x_traffic, 0, 0, 5),
    triangular_membership(x_traffic, 0, 5, 10),
    triangular_membership(x_traffic, 5, 10, 10)
]
distance_mf = [
    triangular_membership(x_distance, 0, 0, 10),
    triangular_membership(x_distance, 0, 10, 20),
    triangular_membership(x_distance, 10, 20, 20)
]
weather_mf = [
    triangular_membership(x_weather, 0, 0, 5),
    triangular_membership(x_weather, 0, 5, 10),
    triangular_membership(x_weather, 5, 10, 10)
]
order_time_mf = [
    triangular_membership(x_order_time, 0, 0, 10),
    triangular_membership(x_order_time, 0, 10, 20),
    triangular_membership(x_order_time, 10, 20, 20)
]
fatigue_mf = [
    triangular_membership(x_fatigue, 0, 0, 5),
    triangular_membership(x_fatigue, 0, 5, 10),
    triangular_membership(x_fatigue, 5, 10, 10)
]

# Membership functions for outputs
bonus_mf = [
    triangular_membership(x_bonus, 0, 0, 5),
    triangular_membership(x_bonus, 0, 5, 10),
    triangular_membership(x_bonus, 5, 10, 10)
]
delivery_mf = [
    triangular_membership(x_delivery, 0, 0, 15),
    triangular_membership(x_delivery, 0, 15, 30),
    triangular_membership(x_delivery, 15, 30, 30)
]
rating_mf = [
    triangular_membership(x_rating, 0, 0, 2.5),
    triangular_membership(x_rating, 0, 2.5, 5),
    triangular_membership(x_rating, 2.5, 5, 5)
]

# Load the actual Grab logo image
try:
    grab_logo_img = Image.open("/content/z6906576951046_821b51e90a927be31e52ae48bf1089f7.jpg")
    # Resize the image for better display if needed
    grab_logo_img = grab_logo_img.resize((400, 200)) # Increased resize size again
except FileNotFoundError:
    print("Error: Grab logo image not found at the specified path.")
    # Create a dummy logo if the file is not found
    from PIL import Image, ImageDraw, ImageFont
    def create_dummy_logo(size=(150, 75)):
        img = Image.new('RGB', size, color = (0, 176, 80)) # Grab green
        d = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 40)
        except IOError:
            font = ImageFont.load_default()
        d.text((15,15), "Grab", fill=(255,255,255), font=font)
        return img
    grab_logo_img = create_dummy_logo()


# ===== Hàm tính toán & hiển thị =====
def calculate_outputs_with_logo(traffic, distance, weather, order_time, fatigue, image_file): # Kept image_file for interact but won't use it
    # Công thức giả định
    bonus = (traffic * 0.4 + weather * 0.3 + fatigue * 0.3) * (distance / 10)
    delivery_time = order_time + distance * 2 - traffic * 0.8 - weather * 0.5
    delivery_time = max(0, delivery_time)
    rating = max(0, min(5, 5 - delivery_time / 10 + bonus / 20))

    # ===== Figure 1: Inputs =====
    fig1, ax = plt.subplots(2, 3, figsize=(15, 8)) # Reverted height
    fig1.patch.set_facecolor('#F7FBFF')

    # Input values table
    ax[0,0].axis("off")
    table_input = [
        ["Traffic", traffic],
        ["Distance (km)", distance],
        ["Weather", weather],
        ["Order Time (min)", order_time],
        ["Fatigue", fatigue]
    ]
    ax[0,0].table(cellText=table_input, colLabels=["Input", "Value"],
                  cellLoc='center', loc='center', colWidths=[0.5, 0.3])
    ax[0,0].set_title("Current Inputs", fontsize=14, fontweight='bold')

    # Input bar chart
    ax[0,1].bar(["Traffic", "Distance", "Weather", "Order Time", "Fatigue"],
                [traffic, distance, weather, order_time, fatigue], color='#FF5722')
    ax[0,1].set_title("Input Comparison")

    # Display Grab Logo
    ax[0,2].axis("off")
    ax[0,2].imshow(grab_logo_img, interpolation='nearest') # Added interpolation
    # Removed the title for the logo axis


    # Membership plots for inputs
    ax[1,0].plot(x_traffic, traffic_mf[0], label="poor")
    ax[1,0].plot(x_traffic, traffic_mf[1], label="normal")
    ax[1,0].plot(x_traffic, traffic_mf[2], label="good")
    ax[1,0].set_title("Traffic Condition")
    ax[1,0].legend()

    ax[1,1].plot(x_distance, distance_mf[0], label="short")
    ax[1,1].plot(x_distance, distance_mf[1], label="medium")
    ax[1,1].plot(x_distance, distance_mf[2], label="long")
    ax[1,1].set_title("Distance")
    ax[1,1].legend()

    ax[1,2].plot(x_weather, weather_mf[0], label="bad")
    ax[1,2].plot(x_weather, weather_mf[1], label="normal")
    ax[1,2].plot(x_weather, weather_mf[2], label="good")
    ax[1,2].set_title("Weather")
    ax[1,2].legend()

    plt.tight_layout()
    plt.show()

    # Figure 2: More Inputs (Membership Functions)
    fig2, ax2 = plt.subplots(1, 2, figsize=(10, 4))
    ax2[0].plot(x_order_time, order_time_mf[0], label="short")
    ax2[0].plot(x_order_time, order_time_mf[1], label="medium")
    ax2[0].plot(x_order_time, order_time_mf[2], label="long")
    ax2[0].set_title("Order Time")
    ax2[0].legend()

    ax2[1].plot(x_fatigue, fatigue_mf[0], label="low")
    ax2[1].plot(x_fatigue, fatigue_mf[1], label="medium")
    ax2[1].plot(x_fatigue, fatigue_mf[2], label="high")
    ax2[1].set_title("Fatigue Level")
    ax2[1].legend()
    plt.tight_layout()
    plt.show()

    # ===== Figure 3: Outputs =====
    fig3, ax3 = plt.subplots(1, 3, figsize=(15, 4))
    # Bonus
    ax3[0].plot(x_bonus, bonus_mf[0], label="low")
    ax3[0].plot(x_bonus, bonus_mf[1], label="medium")
    ax3[0].plot(x_bonus, bonus_mf[2], label="high")
    ax3[0].fill_between(x_bonus, 0, fuzz.interp_membership(x_bonus, bonus_mf[1], bonus), alpha=0.3)
    ax3[0].axvline(bonus, color='k')
    ax3[0].set_title("Incentive Bonus")
    ax3[0].legend()

    # Delivery Time
    ax3[1].plot(x_delivery, delivery_mf[0], label="fast")
    ax3[1].plot(x_delivery, delivery_mf[1], label="normal")
    ax3[1].plot(x_delivery, delivery_mf[2], label="slow")
    ax3[1].fill_between(x_delivery, 0, fuzz.interp_membership(x_delivery, delivery_mf[1], delivery_time), alpha=0.3)
    ax3[1].axvline(delivery_time, color='k')
    ax3[1].set_title("Delivery Time")
    ax3[1].legend()

    # Rating
    ax3[2].plot(x_rating, rating_mf[0], label="low")
    ax3[2].plot(x_rating, rating_mf[1], label="medium")
    ax3[2].plot(x_rating, rating_mf[2], label="high")
    ax3[2].fill_between(x_rating, 0, fuzz.interp_membership(x_rating, rating_mf[2], rating), alpha=0.3)
    ax3[2].axvline(rating, color='k')
    ax3[2].set_title("Driver Rating")
    ax3[2].legend()

    plt.tight_layout()
    plt.show()

# Re-run interact with the new function
interact(
    calculate_outputs_with_logo,
    traffic=traffic_slider,
    distance=distance_slider,
    weather=weather_slider,
    order_time=order_time_slider,
    fatigue=fatigue_slider,
    image_file=upload_widget # Still include for interact, but it won't be used in the function
)
