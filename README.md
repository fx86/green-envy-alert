# 🚨 Green Envy Alert 🚨

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python Version](https://img.shields.io/badge/python-3.6%2B-blue)

**Never miss your chance to buy that graphics card again!**

A powerful, automated product availability checker and notification system designed specifically for monitoring NVIDIA GPU availability (and other hard-to-get products).

## 🔥 Features

- **Real-time product monitoring** - Check if that elusive GPU is finally available
- **Multi-method availability detection** - Uses both BeautifulSoup and Selenium for reliable detection
- **Instant email notifications** - Get alerted immediately when stock is detected
- **Low resource usage** - Perfect for running on small VPS instances or home servers
- **Cron-job friendly** - Designed to work perfectly with scheduled execution

## 📋 Requirements

- Python 3.6+
- Chrome/Chromium (for Selenium fallback method)
- Chrome WebDriver
- An email account for notifications

## 🚀 Quick Start

1. **Clone the repository:**
   ```
   git clone https://github.com/yourusername/green-envy-alert.git
   cd green-envy-alert
   ```

2. **Setup virtual environment:**
   ```
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file with:
   ```
   EMAIL_RECIPIENTS=your.email@example.com
   EMAIL_GPU_TEMPLATE_KEY=your_sendune_template_key
   ```

4. **Run the script:**
   ```
   ./venv/bin/python sku-alert.py
   ```

## ⏱️ Setting up a Cron Job

For automatic checking, add to your crontab:

```bash
# Check every 15 minutes
*/15 * * * * cd /path/to/green-envy-alert && ./venv/bin/python sku-alert.py >> alerts.log 2>&1
```

## 🔧 Customization

Edit the `sku-alert.py` file to monitor different products:

```python
# Change this URL to monitor a different product
PRODUCT_URL = "https://your-product-url-here.com/product/item"
```

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Feel free to submit a Pull Request.

---

⭐ If this tool helps you grab that elusive GPU, consider starring the repository! ⭐
