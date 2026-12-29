---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-c
commit: f1d054bbed4dced5379b2a9cc54f0eb8a16cd453
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, load-module-c (PR 1971, E900.858)

Base do diff: `345520248bb53fa838bcffed4fb0274e4a1cbe1a`. Só testes e o fragmento do changelog; nenhum teste novo e nenhuma guarda de produção.

- ci: f1d054bbed4dced5379b2a9cc54f0eb8a16cd453 verde

afrouxamento real: não · a árvore sintática dos 12 módulos é a da base quando a troca de carga é desfeita, fora os programas em texto rodados em processo filho; nenhuma asserção, valor esperado ou marca de pulo muda, e o defeito posto na ferramenta segue derrubando os testes amostrados.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A contagem dos 12 módulos é a mesma na base e no head, sem pulo novo | CT-01: carga dos 12 módulos nas duas árvores, sem rodar; CT-02: árvore sintática | módulo que deixa de carregar; teste que some ou ganha marca | passou: 769 e 769, listas de ids idênticas |
| Um defeito na ferramenta ainda derruba o teste que o cobria | CT-03: quatro defeitos, um por vez, em cópia descartável | carga em processo filho e no processo do teste | passou: os quatro derrubam |
| Nenhum teste lê ou apaga a pasta real das cópias | CT-04: rodadas com pasta pessoal e de estado descartáveis; leitura do diff | pasta real | passou no que foi rodado e lido |
| Os módulos permitidos passam no head | CT-05: os três arquivos da etapa | n/a | passou: 5, 82 e 174 testes, `OK` |

## Cenários e resultado real

**CT-01.** `unittest.defaultTestLoader` sobre os 12 módulos, em cópias extraídas da base e do head: 769 testes em cada uma, mesmos ids, nenhum com marca de pulo de classe ou método e nenhum `expectedFailure`, nas duas. Isso não mede o pulo decidido durante a execução: nos módulos rodados aqui (base e deps) não houve pulo no head; nos outros dez vale o CT-02, que não mostra chamada de pulo nova, e o check `teto de pulados` verde.

**CT-02.** Desfeita a troca (e tirados os dois `import`), 7 módulos saem com árvore igual e 5 diferem só nos programas em texto e no que os monta: `Principal` (base), `CARGA`, `FILHO`, `GANCHO`, `ManifestoPorFd` e `Promover` (deps), `ROTEIRO` (interrompida), `Entregues` e `Autores` (varrer). Lidas as linhas: só a forma de carregar muda. Os programas que rodam com `-I` passam a ter `tests/` no caminho de importação (os de `ROTEIRO` e de varrer já tinham); nenhum arquivo de `tests/` tem nome de módulo da biblioteca padrão.

**CT-03.** Cada caso rodou antes sem o defeito (`OK`) e depois com ele, em `bin/forge-copia`:

| Defeito | Carga exercitada | Teste | Com o defeito |
|---|---|---|---|
| arquivo que não é comum deixa de ser recusado | filho `FILHO` | os dois de FIFO de `ManifestoPorFd` | 2 falhas |
| a promoção passa a copiar entre montagens | filho `GANCHO` | `test_p2_9_outra_montagem_recusa_sem_copiar` | 1 falha |
| o sinal de término deixa de ser tratado | filho `corte.py` | `test_corte_do_atalho_nao_deixa_o_git_vivo` | 2 falhas (os dois sinais) |
| o sinal ignorado passa a ser tratado | no processo do teste | `test_sinal_ignorado_segue_ignorado_e_o_tratador_de_antes_volta` | 1 erro |

A amostra é só de base e deps (limite de carga da etapa).

**CT-04.** As rodadas usaram `HOME` e `XDG_STATE_HOME` em pastas vazias do scratchpad. O diff não muda como os testes montam o ambiente, e nenhum dos 12 módulos escreve o caminho da pasta real. Os módulos não rodados aqui não foram observados em execução.

**CT-05.** `python3 -m unittest tests/test_apoio_carregar.py`: 5 testes, `OK`. `tests/test_forge_copia_base.py`: 82, `OK`. `tests/test_forge_copia_deps.py`: 174, `OK`.

## Merge com a develop, CI e mutação
- Árvore do merge de `commit:` com a `develop` em `0b21a2b23`: sem conflito; a `develop` não mudou, desde a base, a ferramenta, o apoio nem os 12 módulos.
- CI do `commit:`: suíte nas 10 partes, teto de pulados, catraca e instalação verdes; só `bateria (espera parecer)` pendente.
- `bin/forge-mutante --cobertura --base 345520248bb53fa838bcffed4fb0274e4a1cbe1a`: saída 0, nenhuma condição sem mutante. Sem spec própria, porque não há guarda nova.
- `forge-testes --vermelho`: não se aplica, sem teste novo; a prova de falha é o CT-03.
