import json
from django.views.decorators.http import require_POST
from django.shortcuts import render
from django.http import JsonResponse
from .models import Zawodnik

def strona_glowna(request):
    return render(request, 'zawodnicy/index.html')

def api_zawodnicy(request):
    filtr_aktywnosci = request.GET.get('aktywny')
    zawodnicy_lista = Zawodnik.objects.all()

    if filtr_aktywnosci == 'true':
        zawodnicy_lista = zawodnicy_lista.filter(aktywny_w_grze=True)
    elif filtr_aktywnosci == 'false':
        zawodnicy_lista = zawodnicy_lista.filter(aktywny_w_grze=False)

    dane = {
        "items": [
            {
                "id": z.id,
                "imie_nazwisko": z.imie_nazwisko,
                "druzyna": z.druzyna,
                "pozycja": z.pozycja,
                "numer_koszulki": z.numer_koszulki,
                "aktywny": z.aktywny_w_grze
            }
            for z in zawodnicy_lista
        ]
    }
    return JsonResponse(dane)

def lista_zawodnikow_api(request):
    zawodnicy = Zawodnik.objects.filter(aktywny_w_grze=True).order_by('imie_nazwisko')[:5]
    dane = list(zawodnicy.values('imie_nazwisko', 'druzyna', 'pozycja', 'wzrost', 'kategoria'))
    return JsonResponse({'zawodnicy': dane})
@require_POST
def dodaj_zawodnika(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Niepoprawny format JSON."}, status=400)

    if not isinstance(data, dict):
        return JsonResponse({"ok": False, "error": "Oczekiwano obiektu JSON."}, status=400)

    imie_nazwisko = str(data.get("imie_nazwisko", "")).strip()
    druzyna = str(data.get("druzyna", "")).strip()
    pozycja = str(data.get("pozycja", "")).strip()
    numer_raw = data.get("numer_koszulki", "")
    aktywny = bool(data.get("aktywny_w_grze", True))

    if not imie_nazwisko or not druzyna or not pozycja:
        return JsonResponse({"ok": False, "error": "Wypełnij wszystkie wymagane pola tekstowe."}, status=400)

    if len(imie_nazwisko) > 100 or len(druzyna) > 100 or len(pozycja) > 50:
        return JsonResponse({"ok": False, "error": "Wprowadzony tekst jest za długi."}, status=400)

    try:
        numer_koszulki = int(numer_raw)
        if numer_koszulki < 0 or numer_koszulki > 99:
            return JsonResponse({"ok": False, "error": "Numer koszulki musi być z zakresu 0–99."}, status=400)
    except (ValueError, TypeError):
        return JsonResponse({"ok": False, "error": "Numer koszulki musi być liczbą całkowitą."}, status=400)

    try:
        zawodnik = Zawodnik.objects.create(
            imie_nazwisko=imie_nazwisko,
            druzyna=druzyna,
            pozycja=pozycja,
            numer_koszulki=numer_koszulki,
            aktywny_w_grze=aktywny,
        )
    except Exception as e:
        return JsonResponse({"ok": False, "error": f"Błąd zapisu do bazy: {e}"}, status=400)

    return JsonResponse({
        "ok": True,
        "id": zawodnik.id,
        "imie_nazwisko": zawodnik.imie_nazwisko,
    }, status=201)