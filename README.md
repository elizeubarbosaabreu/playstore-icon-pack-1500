# Ícones Geométricos — Top 1500 apps da Play Store

Pacote de **1500 ícones originais**, em estilo **geométrico flat**, um para cada um dos
1500 aplicativos mais baixados da Google Play Store. Cada ícone é **arte original gerada
algoritmicamente**: nenhum deles reproduz, copia ou deriva do ícone real do aplicativo.

![amostra](docs/sample.svg)

## O que tem aqui

| Pasta / arquivo | Conteúdo |
| --- | --- |
| `icons/svg/` | 1500 ícones vetoriais (512×512, um `<rect>` de fundo + marca geométrica) |
| `icons/png/` | 1500 PNGs 512×512 com fundo arredondado, prontos para uso direto |
| `manifest.json` | metadados: ranking, package, nome, categoria, downloads, motivo e paleta |
| `index.html` | galeria navegável (busca + filtro por categoria), abre sem servidor |
| `docs/sample.svg` | amostra com 24 ícones em grade |
| `build.py`, `finish.py`, `scrape.py`, `details.py`, `merge.py` | gerador completo (reproduz o pacote a partir de `data/apps_final.json`) |
| `data/apps_final.json` | lista final usada (ranking, package, nome, categoria, downloads) |

## Como os ícones foram feitos

1. **Ranking** — os apps foram coletados da própria Google Play Store (busca por ~480 termos em
   5 países: US, BR, IN, ID, MX; 10442 candidatos únicos) e ordenados pelo **número exato de
   downloads** de cada um. O 1500º colocado tem 28,9 milhões downloads; o 1º, 24,2 bilhões.
2. **Desenho** — cada ícone é gerado a partir de um `SHA-256` do *package name*, que escolhe:
   - um de **14 motivos geométricos** (`ring`, `stack`, `fan`, `orbit`, `grid`, `chevron`, `hex`,
     `quad`, `stair`, `lens`, `cross`, `wave`, `tri`, `split`);
   - a contagem de elementos (3–6), a variante interna e a rotação (0–90°);
   - uma de **16 paletas**, escolhida pela categoria do app (Comunicação = azul, Finanças = verde,
     Jogos = roxo, Fotografia = âmbar, …).
   As 1500 combinações são verificadas como **únicas** na geração.
3. **Consistência** — todos usam o mesmo grid de 512px, canto arredondado de 116px, marca branca
   com um acento de cor e fundo chapado, o que mantém a leitura em 48px.

### Distribuição

| Categoria | Ícones |
| --- | --- |
| Ferramentas | 154 |
| Finanças | 132 |
| Produtividade | 92 |
| Compras | 90 |
| Entretenimento | 89 |
| Comunicação | 74 |
| Fotografia | 70 |
| Música e áudio | 60 |
| Social | 53 |
| Saúde e fitness | 52 |
| Jogos casuais | 44 |
| Jogos de esporte | 43 |
| Educação | 41 |
| Vídeo | 40 |
| Jogos educativos | 40 |
| Simulação | 36 |
| Livros e referência | 35 |
| Personalização | 33 |
| Negócios | 31 |
| Jogos de ação | 29 |
| Comida e bebida | 25 |
| Jogos arcade | 23 |
| Corrida | 23 |
| Quebra-cabeças | 17 |
| Notícias | 16 |
| Estilo de vida | 16 |
| Mapas | 16 |
| Namoro | 15 |
| RPG | 14 |
| Viagem e local | 13 |
| Cassino | 12 |
| Jogos de música | 10 |
| Estratégia | 9 |
| Jogos de aventura | 8 |
| Jogos de tabuleiro | 8 |
| Jogos de palavras | 6 |
| Jogos de cartas | 6 |
| Arte e design | 5 |
| Medicina | 5 |
| Automotivo | 3 |
| Quadrinhos | 3 |
| Casa | 3 |
| Perguntas e respostas | 2 |
| Beleza | 2 |
| Família | 2 |

Motivos: orbit (125), fan (125), split (115), tri (114), ring (111), stair (109), hex (108), lens (103), stack (103), wave (101), chevron (99), quad (98), cross (95), grid (94)

## Top 10 do ranking

| # | App | Package | Categoria | Downloads |
| --- | --- | --- | --- | --- |
| 1 | **YouTube** | `com.google.android.youtube` | Vídeo | 24,2 bi+ |
| 2 | **Speech Recognition & Synthesis** | `com.google.android.tts` | Ferramentas | 24,2 bi+ |
| 3 | **Google Chrome** | `com.android.chrome` | Comunicação | 23,6 bi+ |
| 4 | **Google Maps** | `com.google.android.apps.maps` | Viagem e local | 23 bi+ |
| 5 | **Gmail** | `com.google.android.gm` | Comunicação | 22,7 bi+ |
| 6 | **Google** | `com.google.android.googlequicksearchbox` | Ferramentas | 22,1 bi+ |
| 7 | **Google Photos** | `com.google.android.apps.photos` | Fotografia | 15,1 bi+ |
| 8 | **Google Drive** | `com.google.android.apps.docs` | Produtividade | 14,8 bi+ |
| 9 | **Google Meet** | `com.google.android.apps.tachyon` | Comunicação | 14,3 bi+ |
| 10 | **Gboard - the Google Keyboard** | `com.google.android.inputmethod.latin` | Ferramentas | 14,2 bi+ |

## Uso

```html
<img src="icons/svg/com_whatsapp.svg" width="96" alt="WhatsApp">
```

```python
import json
apps = json.load(open("manifest.json"))
print(apps[0]["appId"], apps[0]["installsText"])
```

Para regenerar tudo: `python3 build.py && python3 finish.py`.

### APK de icon pack (instalável)

`GeometricIcons-1500.apk` é um **pacote de ícones** no formato ADW/Nova, pronto para instalar e
aplicar em launchers compatíveis (Nova, Lawnchair, Niagara, Action, Smart Launcher etc.). Contém
os 1500 PNGs como drawables, `res/xml/appfilter.xml` (9300 mapeamentos: componentes reais de
referência + varredura de atividades prováveis por package) e `res/xml/drawable.xml` para o
seletor manual. Launchers de fábrica (Pixel/Samsung/Xiaomi) não suportam icon packs.

Para regenerar o APK: `python3 build_apk.py` (requer JDK + Android SDK com build-tools 34 e
platform android-34; assinado com keystore de depuração gerado em `build_android/debug.jks`).

## Licença e marcas

- **Arte: MIT** — use, modifique e redistribua livremente (veja `LICENSE`).
- **Marcas:** nomes, packages e categorias dos aplicativos são propriedade dos respectivos donos e
  aparecem aqui **apenas como rótulo/identificador** do ícone correspondente. Não há afiliação,
  endosso ou reprodução das marcas visuais originais.

Dados coletados da Google Play Store em 2026-12-18. Downloads exatos via campo `realInstalls`.
