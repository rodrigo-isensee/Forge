---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpa-deps
commit: fd44c9ad81b2610a99c493a3c7a25e31eb0917fa
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, corte C9, volta 1 (registro das dependências no limpeza.jsonl, E900.2091)

Delta `93c4e512..fd44c9ad` do PR 2132. A cópia que sai com a pasta do modelo grava antes a linha `dependencias`; sem gravar, fica. Nenhum defeito reproduzido. A rodada 1 vale e está no fim, sem mudança.

afrouxamento real: sim. Contra a `develop`, uma cópia com dependências do modelo, que hoje fica, passa a ser apagada fora do sandbox, com as perdas declaradas na rodada 1. O delta desta volta não afrouxa nada sobre o head anterior: só acrescenta uma condição para apagar.

- ci: fd44c9ad81b2610a99c493a3c7a25e31eb0917fa verde

`gh pr checks 2132` neste head: 10 partes da suíte, 3 jobs de mutação, teto de pulados, catraca e instalação verdes; pendente só `bateria (espera parecer)`; pulados os de push na develop e a cobertura informativa.

## Prova própria (head anterior 93c4e51, head novo fd44c9a, develop 49740a7)
Projeto de mentira em pasta temporária nova, com HOME, origem e estado próprios; `gh`, `npm` e `cp` falsos.

| Obrigação | Fronteira protegida | Head anterior | Head novo |
|---|---|---|---|
| linha com motivo, caminho, sha do HEAD, chave, `fora`, `nomes` | clone e worktree, raiz e `web/` (8 casos) | sai, sem linha | sai, uma linha, campos certos e `head` igual ao da cópia |
| contagem fora da âncora | sem cache; 2 arquivos em `.vite` e `.cache` e 1 pasta vazia | sem linha | `fora` 0 e `nomes` vazio; `fora` 2 com os 2 nomes (a pasta não conta) |
| teto e forma da linha | 3.003 arquivos, quebra de linha, byte não UTF-8, nome de 250 caracteres | sem linha | 1 linha ASCII de 644 bytes, `fora` 3003, 5 nomes, maior com 200, arquivo 0600 |
| sem gravar, fica | registro é pasta; estado sem escrita; escrita que falha no meio (`ulimit -f`) | sai nos três | fica nos três, volta ao nome, `.lixo` vazio, registro intacto |
| cópia sem pasta do modelo | limpa, suja, arquivo novo, ignorado, commit, stash; com e sem escrita no estado (12 casos) | igual à develop | igual à develop e ao head anterior (mesmo rc, veredito e mensagem, sem os caminhos e shas); sem registro criado |

Na `develop`, toda cópia com dependências fica (rc=2, `mudança ou arquivo novo`).

## Sandbox (pasta de estado sem escrita)
Simulação: pasta e arquivos do estado sem permissão de escrita, sem capacidades (`setpriv`). No sandbox real o erro é de sistema de arquivos somente leitura; os dois são `OSError`, o mesmo ramo do código. Não rodei contra o estado real.

- `limpar` com a trava já criada: a cópia com dependências fica (rc=1), diz `não gravei o limpeza.jsonl` e manda rodar fora do sandbox; `git status` limpo depois. Fora dele, a mesma cópia sai com a linha.
- `limpar` sem a trava: recusa na trava (rc=2), como já fazia o head anterior.
- `varrer --apagar`: recusa na trava (rc=2), antes de olhar qualquer cópia.
- Cópia sem pasta do modelo: sai como antes.
- Piora o uso de hoje: não. Na `develop` a cópia com dependências já fica no sandbox. Mudam a mensagem, o rc (2 para 1) e uma ida ao `.lixo/` com volta ao nome. Contra o head anterior, que apagava ali, a volta é mais restritiva.

## Testes do delta
`python3 -m unittest tests.test_copia_limpa_deps`: 27 testes, OK. Suíte inteira e mutação não rodaram nesta máquina.

`forge-testes --vermelho 93c4e512f0cc7a05465134c7636498f63bec23ef --modulos test_copia_limpa_deps`, rc=0 (rodado como root, aviso da ferramenta):

```
vermelho: base=93c4e512f0cc head=3a24930213bf módulos=test_copia_limpa_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-limpa-deps.md, docs/qa/v052-copia-limpa-deps.md
contagem: não prova (passa na base)=20; prova (API ausente)=1; prova (asserção)=6
```

O head `3a249302` é o `fd44c9ad` mais o commit do parecer da rodada 1. Dos 9 testes novos, 7 provam; os 2 que passam na base são de preservar comportamento, e os mutantes LD32, LD36 e LD38 os derrubam.

## Mutantes (registro do CI do PR)
Logs dos 3 jobs `mutação (specs do diff)` deste head: LD1 a LD16, LD17 a LD31 e LD32 a LD43 (`-3`), os 43 com `morreu`. As linhas de guarda do delta têm mutante (LD32 a LD43), um por operando em `if deps and not registrar(...)`. `forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145`, rc=0, todas `coberta`.

## Sondas
- S7 · `limpar --seco` com o estado sem escrita e a trava criada · espera: só diz se sairia e não apaga · obtido: diz `sairia`; o `limpar` de verdade segura e manda rodar fora do sandbox
- S8 · registro abre e a escrita falha no meio · espera: cópia fica · obtido: fica, volta ao nome, registro com o mesmo tamanho

## Rodada 1

# QA: v052, corte C9 (limpeza de cópia com dependências do modelo, E900.2073)

PR 2132. `limpar` e `varrer` passam a soltar a cópia cuja pasta de dependências bate com a âncora do modelo. Nenhum defeito reproduzido.

afrouxamento real: sim. Uma cópia que antes ficava no disco agora é apagada, e com ela podem sair o conteúdo de subpasta dos caches `.vite` e `.cache` e a edição que manteve o tamanho e teve o mtime reposto (S2 e S3). As duas perdas estão declaradas no cabeçalho de `bin/forge-copia` e cobertas pela decisão D1 do dono (14/12 14:14, resposta 3a).

- ci: 93c4e512f0cc7a05465134c7636498f63bec23ef verde

`gh pr checks 2132` neste head: tudo concluído e verde (10 partes da suíte, os 2 jobs de mutação, teto de pulados, catraca, instalação); pendentes só `bateria (espera parecer)` e `pareceres` (faltam: parecer-qa); os pulados são os de push na develop e a cobertura informativa.

## Plano
- Escopo: `bin/forge-copia` (`limpar` e `varrer`). Fora: o `--instalar` e o `deps --selar`, que este diff não muda. Acessibilidade e permissão de usuário: `n/a` (ferramenta de linha de comando).
- Prova própria, base 49740a7 e head 93c4e51, em projeto de mentira em pasta temporária nova (HOME, origem e estado próprios; `gh`, `npm` e `cp` falsos), nunca sobre cópia real. A primeira cópia instala a própria pelo `clone --instalar`; o modelo e a âncora da chave dela são montados na forma do `deps --selar`, que não roda no sandbox; as cópias seguintes recebem o modelo pelo `--instalar` de verdade.
- Dependências na raiz e numa subpasta direta; cada estado passa pelo `varrer --seco` e pelo `limpar`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 pasta igual ao modelo sai | CT-01, `Solta` | raiz, subpasta, worktree, casa de projeto | passou (base segura, head solta) |
| CA-2 arquivo a mais, a menos ou mudado segura, e o motivo diz o arquivo | CT-02, `Segura` | mesmo tamanho, modo, nome com quebra de linha, nome não UTF-8, FIFO, link | passou |
| CA-3 código não commitado segura | CT-03 | arquivo mudado, novo, ignorado fora da pasta, stash | passou |
| CA-4 commit não enviado segura | CT-04 | um commit local | passou |
| CA-5 cópia sem dependências se comporta como antes | CT-05 | limpa, suja, commit, stash, ignorado; pasta de dependências sem marca | passou (mesmo veredito e mesma mensagem na base e no head) |
| CA-6 tempo com milhares de arquivos | CT-06 | 5.000 e 30.000 arquivos | medido, abaixo |

## Cenários e resultado real
- CT-01 a CT-05, raiz e `web/`: no head saem só a cópia igual ao modelo, a com arquivo em subpasta de `.vite` e a sem dependências limpa; as demais ficam, no `limpar` (rc=2) e no `varrer --seco` (`fica`). Na base, toda cópia com pasta de dependências fica e a limpa sem dependências sai.
- `varrer --apagar` na sonda própria não removeu cópia alguma, na base e no head: o sandbox nega a leitura de processo e a ferramenta segura. A remoção por ele é provada por `test_varrer_diz_que_sairia_e_o_apagar_tira`, verde aqui e no CI.
- Testes que o diff toca, à mão: `python3 -m unittest tests.test_copia_limpa_deps tests.test_testes_tocados`, 288 testes, OK, 1 pulado (`/proc` de outro namespace).
- Suíte inteira e mutação não rodaram nesta máquina.

### Tempo da limpeza (CT-06)
Três rodadas por tamanho, uma medição por vez, 4 CPUs de cota.

| Arquivos na pasta | `limpar --seco` com dependências | `limpar` com dependências | `limpar` sem dependências |
|---|---|---|---|
| 5.000 (head) | 0,27 a 0,28 s | 0,63 a 1,01 s | 0,32 a 0,36 s |
| 30.000 (head) | 0,47 a 0,59 s | 1,91 a 2,11 s | 0,37 a 0,42 s |
| 30.000 (base) | 0,23 a 0,31 s (segura) | 0,21 a 0,33 s (segura) | 0,33 a 0,45 s |

Janela de carga (`cpu.stat`, usage e throttled em µs), início e fim: 5.000, 185802117627 / 120310631137 e 185826528468 / 120313997803; 30.000 head, 185929666386 / 120344590653 e 186026862997 / 120355452592; 30.000 base, 186118427301 / 120369320327 e 186209840450 / 120386907282.

## Vermelho antes do verde
`forge-testes --vermelho 49740a7dbacce91d6437939074ebe30b5c12a145 --modulos test_copia_limpa_deps`, rc=0:

```
vermelho: base=49740a7dbacc head=93c4e512f0cc módulos=test_copia_limpa_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-limpa-deps.md
contagem: não prova (passa na base)=3; prova (API ausente)=2; prova (asserção)=13
```

Os 3 que passam na base são de segurar (a base segura tudo); o que os faz cair são os mutantes.

## Mutantes (registro do CI do PR)
Logs dos dois jobs `mutação (specs do diff)` deste head: LD1 a LD16 (`pedido=v052-copia-limpa-deps`) e LD17 a LD31 (`-2`), os 31 com `morreu`. Lista conferida contra o diff: sem linha de guarda mudada sem mutante. `forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145`, rc=0, todas `coberta`.

## Sondas
- S1 · pasta `.vite-temp` vazia na raiz das dependências · espera: segura (a decisão nomeia só `.vite` e `.cache`) · obtido: segura, motivo `'node_modules/.vite-temp' a mais`
- S2 · arquivo em subpasta de `.cache` das dependências · espera: sai (perda declarada) · obtido: sai
- S3 · arquivo do modelo editado com o mesmo tamanho e mtime reposto · espera: sai (perda declarada) · obtido: sai
- S4 · FIFO em subpasta de cache · espera: segura · obtido: segura, `tipo de arquivo inesperado`
- S5 · marca com chave sem âncora · espera: segura e diz a âncora · obtido: segura, `FileNotFoundError` do manifesto
- S6 · repositório git dentro do cache · espera: segura · obtido: segura, `repositório aninhado`
