import requests
import statistics
from math import sqrt


# ================================
#  CONFIG APIs FOREX
# ================================

# API de prix forex gratuite et fiable
FOREX_API = "https://api.exchangerate.host/latest"


def get_forex_price(pair: str = "EURUSD") -> float:
    """
    Récupère le prix Forex depuis une API fiable.
    pair = "EURUSD", "GBPJPY", "XAUUSD" etc.
    """

    base = pair[:3]
    quote = pair[3:]

    url = f"{FOREX_API}?base={base}&symbols={quote}"

    try:
        data = requests.get(url, timeout=5).json()
        return float(data["rates"][quote])
    except Exception as e:
        raise Exception(f"Erreur API Forex : {e}")


# ================================
#  INDICATEURS TECHNIQUES FOREX
# ================================

def ema(values: list, period: int) -> float:
    """Exponential Moving Average."""
    k = 2 / (period + 1)
    ema_value = values[0]

    for price in values[1:]:
        ema_value = price * k + ema_value * (1 - k)

    return ema_value


def atr(high: list, low: list, close: list, period: int = 14) -> float:
    """Average True Range – mesure de volatilité."""
    trs = []
    for i in range(1, len(close)):
        tr = max(
            high[i] - low[i],
            abs(high[i] - close[i - 1]),
            abs(low[i] - close[i - 1])
        )
        trs.append(tr)

    return sum(trs[-period:]) / period


def rsi(values: list, period: int = 14) -> float:
    """Relative Strength Index pour Forex."""
    gains = []
    losses = []

    for i in range(1, len(values)):
        change = values[i] - values[i - 1]
        if change > 0:
            gains.append(change)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(change))

    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period

    if avg_loss == 0:
        return 100

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


# ================================
#  SIGNALS DE TRADING PRO
# ================================

def generate_signal(price: float, rsi_value: float, ema_fast: float, ema_slow: float, volatility: float) -> str:
    """
    Produit un signal complet pour Forex.
    """

    # 1. Trend → EMA cross
    trend = "BULL" if ema_fast > ema_slow else "BEAR"

    # 2. Momentum → RSI
    if rsi_value < 30:
        momentum = "OVER-SOLD -> BUY"
    elif rsi_value > 70:
        momentum = "OVER-BOUGHT -> SELL"
    else:
        momentum = "NEUTRE"

    # 3. Volatilité
    if volatility > price * 0.002:
        vol_msg = "⚠ Forte volatilité"
    else:
        vol_msg = "Volatilité normale"

    return (
        f"📊 Prix : {price}\n"
        f"📉 EMA Trend : {trend}\n"
        f"💪 RSI : {rsi_value:.2f}\n"
        f"🌪 ATR/Volatilité : {volatility:.5f}\n"
        f"🎯 Momentum : {momentum}\n"
        f"⚡ Info : {vol_msg}"
    )


# ================================
#  MODULE PRINCIPAL POUR JARVIS
# ================================

def analyse_forex(pair: str = "EURUSD") -> dict:
    """
    Analyse forex complète pour JARVIS.
    """

    price = get_forex_price(pair)

    # Données fictives (plus tard : récupérer OHLC réel)
    history = [price * (1 + (x / 10000)) for x in range(-20, 20)]

    rsi_value = rsi(history)
    ema_fast = ema(history, 10)
    ema_slow = ema(history, 30)
    volatility = abs(ema_fast - ema_slow)

    signal_text = generate_signal(price, rsi_value, ema_fast, ema_slow, volatility)

    return {
        "pair": pair,
        "price": price,
        "rsi": rsi_value,
        "ema_fast": ema_fast,
        "ema_slow": ema_slow,
        "volatility": volatility,
        "signal": signal_text
    }
import requests

API_URL = "https://api.binance.com/api/v3/ticker/price"

def get_forex_price(pair: str) -> float:
    """
    Récupère un prix Forex via Binance Futures ou via conversion (si disponible).
    Exemple : EURUSD → EURUSDT + USDUSDT
    """
    symbol = pair.upper() + "T" if "USDT" not in pair.upper() else pair.upper()

    resp = requests.get(API_URL, params={"symbol": symbol})
    data = resp.json()

    if "price" not in data:
        raise Exception(f"Impossible de récupérer le prix pour {pair}")

    return float(data["price"])


def analyse_volatility(pair: str) -> dict:
    """
    Analyse simple de volatilité Forex en fonction des mouvements récents.
    """
    price = get_forex_price(pair)

    # ⚠️ Exemple simplifié - on fera une vraie IA plus tard
    if price > 200:
        vol = "élevée"
    elif price > 100:
        vol = "modérée"
    else:
        vol = "faible"

    signal = "ACHAT" if vol == "faible" else "VENDRE" if vol == "élevée" else "ATTENTE"

    return {
        "pair": pair,
        "price": price,
        "volatility": vol,
        "signal": signal
    }
import requests

API_URL = "https://api.binance.com/api/v3/ticker/price"

def get_forex_price(pair: str) -> float:
    """
    Récupère un prix Forex via Binance Futures ou via conversion (si disponible).
    Exemple : EURUSD → EURUSDT + USDUSDT
    """
    symbol = pair.upper() + "T" if "USDT" not in pair.upper() else pair.upper()

    resp = requests.get(API_URL, params={"symbol": symbol})
    data = resp.json()

    if "price" not in data:
        raise Exception(f"Impossible de récupérer le prix pour {pair}")

    return float(data["price"])


def analyse_volatility(pair: str) -> dict:
    """
    Analyse simple de volatilité Forex en fonction des mouvements récents.
    """
    price = get_forex_price(pair)

    # ⚠️ Exemple simplifié - on fera une vraie IA plus tard
    if price > 200:
        vol = "élevée"
    elif price > 100:
        vol = "modérée"
    else:
        vol = "faible"

    signal = "ACHAT" if vol == "faible" else "VENDRE" if vol == "élevée" else "ATTENTE"

    return {
        "pair": pair,
        "price": price,
        "volatility": vol,
        "signal": signal
    }
import requests

API_URL = "https://api.binance.com/api/v3/ticker/price"

def get_forex_price(pair: str) -> float:
    """
    Récupère un prix Forex via Binance Futures ou via conversion (si disponible).
    Exemple : EURUSD → EURUSDT + USDUSDT
    """
    symbol = pair.upper() + "T" if "USDT" not in pair.upper() else pair.upper()

    resp = requests.get(API_URL, params={"symbol": symbol})
    data = resp.json()

    if "price" not in data:
        raise Exception(f"Impossible de récupérer le prix pour {pair}")

    return float(data["price"])


def analyse_volatility(pair: str) -> dict:
    """
    Analyse simple de volatilité Forex en fonction des mouvements récents.
    """
    price = get_forex_price(pair)

    # ⚠️ Exemple simplifié - on fera une vraie IA plus tard
    if price > 200:
        vol = "élevée"
    elif price > 100:
        vol = "modérée"
    else:
        vol = "faible"

    signal = "ACHAT" if vol == "faible" else "VENDRE" if vol == "élevée" else "ATTENTE"

    return {
        "pair": pair,
        "price": price,
        "volatility": vol,
        "signal": signal
    }
