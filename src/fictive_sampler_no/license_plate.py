import random
import string

# Two-letter prefixes assigned by Statens vegvesen — every combination a real
# trafikkstasjon (or the special EV/gas/hydrogen/CD groups) hands out.
# Sampling from the *complement* of this set guarantees a fictive plate.
ASSIGNED_PREFIXES: frozenset[str] = frozenset({
    # Electric / alternative-fuel / diplomatic
    "EL", "EK", "EV", "EB", "EC", "ED", "EE", "EF", "EH", "EJ",
    "EN", "EP", "ER", "EA", "EU", "GA", "HY", "CD",

    # Akershus
    "BL", "BN", "BP", "BR", "BS", "BT", "BU", "BV", "BX", "BY", "BZ", "CA", "CB",  # Asker/Bærum
    "BC", "BD", "BE", "BF", "BH", "BJ", "BK",  # Drøbak
    "CV", "CX", "CY", "CZ", "CU",  # Jessheim
    "CC", "CE", "CF", "CH", "CJ", "CK", "CL", "CN", "CP", "CR", "CS", "CT",  # Lillestrøm

    # Buskerud
    "KE", "KF", "KH", "KJ", "KK", "KL", "KN", "KP", "KR", "KS",  # Drammen
    "KB", "KC", "KD",  # Gol
    "JU", "JV", "JX", "JY", "JZ", "KA",  # Hønefoss
    "KT", "KU", "KV", "KX", "KY",  # Kongsberg

    # Østfold
    "AD", "AR", "AS", "AT", "AU", "AV", "AW", "DW", "FL", "ES",  # Hafslund (tidl. Fredrikstad)
    "AA", "AB", "AC",  # Halden
    "AX", "AY", "AZ", "BA",  # Moss
    "AJ", "AK", "AL", "AN", "AP", "FN", "BW",  # Mysen
    "AE", "AF", "AH",  # Sarpsborg

    # Oslo
    "DA", "DB", "DC", "DD", "DE", "DF", "DH", "DJ", "DK", "DL",
    "DN", "DP", "DR", "DS", "DT", "DU", "DV", "DX", "DY", "DZ",

    # Innlandet
    "HB", "HC", "HD", "HE", "HA", "FZ",  # Elverum
    "JR", "JS", "JT",  # Fagernes
    "JC", "JD", "JE", "JF", "JH", "JJ", "JK", "JL", "JN", "JP",  # Gjøvik
    "FS", "FT", "FU", "FV", "FX", "FY", "FW", "ET",  # Hamar
    "HJ", "HK", "HL", "HN", "HP", "HR",  # Kongsvinger
    "HS", "HT", "HU", "HV", "HX", "FB",  # Lillehammer
    "HZ", "JA", "JB",  # Otta
    "HF", "HH",  # Tynset

    # Vestfold
    "KZ", "LA", "LB", "LC", "LD",  # Horten
    "LS", "LT", "LU", "LV", "LX", "LZ", "NA", "NB", "NC",  # Larvik
    "LY",  # Sandefjord
    "LH", "LJ", "LK", "LL", "LN", "LP", "LR",  # Tønsberg

    # Telemark
    "NV", "NX", "NY", "NZ",  # Notodden
    "PA", "PB",  # Rjukan
    "ND", "NE", "NF", "NH", "NJ", "NK", "NL", "NN", "NP", "NR", "NT", "NU",  # Skien

    # Agder
    "PC", "PD", "PE", "PF", "PH", "PJ", "PK",  # Arendal
    "RA", "RB",  # Flekkefjord
    "PN", "PP", "PR", "PS", "PT", "PU", "PV", "PW",  # Kristiansand
    "PX", "PY", "PZ", "RC", "RD",  # Mandal
    "PL", "LF",  # Setesdal

    # Rogaland
    "RZ", "SA", "SB",  # Egersund
    "SC", "SD", "SE", "SF", "SH", "SJ", "SK", "SL",  # Haugesund
    "RE", "RF", "RH", "RJ", "RK", "RL", "RN", "RP", "RR", "RS", "RT", "RU", "RV", "RX", "RY", "RW",  # Stavanger

    # Vestland
    "SN", "SP", "SR", "SS", "ST", "SU", "SV", "SX", "SY", "SZ", "TA", "TB", "TC", "TD", "TE", "HW",  # Bergen
    "TV", "TX", "TY", "TZ",  # Førde
    "UA", "UB",  # Nordfjordeid
    "TS", "TT", "TU",  # Odda
    "UC", "UD",  # Sogndal
    "TL", "TN", "TP", "TR",  # Stord
    "TF", "TH", "TJ", "TK",  # Voss

    # Møre og Romsdal
    "UX", "UY", "UZ", "VA",  # Kristiansund
    "UR", "US", "UT", "UU", "UV",  # Molde
    "VB", "VC",  # Sunndalsøra
    "UN", "UP", "BB",  # Ørsta
    "UE", "UF", "UH", "UJ", "UK", "UL",  # Ålesund

    # Trøndelag
    "XA", "XB", "XC",  # Brekstad
    "XK", "XL", "VW",  # Levanger
    "XR", "XS", "XT", "XU",  # Namsos
    "VX", "VY", "VZ",  # Orkdal
    "XD", "XE", "XF", "XH", "XJ", "XW",  # Steinkjer
    "XN", "XP", "YW",  # Stjørdal
    "VS", "VT",  # Støren
    "FP", "VD", "VE", "VF", "VH", "VJ", "VK", "VL", "VN", "VP", "VR", "VU", "VV", "NW",  # Trondheim

    # Nordland
    "YE", "YF", "YH", "YJ", "FD", "EZ",  # Bodø
    "YK", "YL",  # Fauske
    "YA", "YB", "YC", "YD",  # Mo i Rana
    "XV", "XX", "XY", "XZ", "FA",  # Mosjøen
    "YN", "YP", "YR", "YS",  # Narvik
    "YU", "YV", "YX",  # Sortland
    "YT", "YY",  # Svolvær

    # Troms
    "ZD", "ZF", "ZJ", "EX",  # Finnsnes
    "YZ", "ZA", "ZB", "TW",  # Harstad
    "FK", "SW",  # Storslett
    "ZC", "ZE", "ZH", "ZK", "ZL", "FC",  # Tromsø

    # Finnmark
    "ZT", "ZU", "ZV", "ZY", "ZW", "UW",  # Alta
    "ZX", "FF",  # Hammerfest
    "ZS", "EY",  # Kirkenes
    "ZZ", "CW",  # Lakselv
    "FR", "ZP", "ZR", "LE",  # Vadsø

    # Svalbard
    "ZN", "FH",
})

ALL_PREFIXES: frozenset[str] = frozenset(
    a + b for a in string.ascii_uppercase for b in string.ascii_uppercase
)

UNASSIGNED: frozenset[str] = ALL_PREFIXES - ASSIGNED_PREFIXES

_UNASSIGNED_LIST = sorted(UNASSIGNED)


def random_fictive_plate() -> str:
    """Return a Norwegian-format license plate (e.g. 'II 54321') whose
    two-letter prefix is NOT issued by any trafikkstasjon — guaranteed
    not to match a real registration."""
    prefix = random.choice(_UNASSIGNED_LIST)
    number = random.randint(10000, 99999)
    return f"{prefix} {number}"
