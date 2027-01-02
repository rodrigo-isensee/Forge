---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-i227
commit: 7e4c0b4d066a2885120e48b4a5975a839e2f4b36
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2027-01-01
---
# QA: v052, I-227 no hook `conformidade` (E900.1689, PR 2085)

## 1.ª rodada (head d321aca02346): reprovada

Veredito da 1.ª rodada: reprovado, por um defeito provado na condição da exceção nova. O valor que vale é o do cabeçalho e o da revalidação, no fim do arquivo.

Afrouxamento na 1.ª rodada: sim. O caso aprovado (anotar e conferir entrega de outro pedido) e um a mais, fora dele (A1). Nenhum teste saiu nem deixou de rodar: o diff só acrescentava testes, fixtures e mutantes.

O repositório é público: a forma que reproduz o A1 fica só no relatório da etapa.

CI lido na 1.ª rodada: verde no head d321aca02346.

### Apontamentos da 1.ª rodada
- A1 (bloqueante) hooks/conformidade.py:1880 · a condição da exceção é mais larga que o caso aprovado: uma forma que a base recusa passa a ser aceita e a ferramenta grava no próprio pedido de exemplo. Reproduzido em projeto descartável; corrigir com teste e mutante.
- A2 (recomendado) hooks/conformidade.py:3169 · a recusa no próprio pedido diz a causa, mas o "Corrigir:" sai cortado antes da orientação; texto igual ao da base.

### Detalhe dos apontamentos
**A1.** Severidade média: a gravação é a da ferramenta, que só acrescenta, e no ensaio as linhas antigas ficaram intactas. Bloqueia porque contraria o critério "no próprio pedido seguem recusados" e o critério de reversão do PR. Dono: tech-lead.

**A2.** Severidade baixa, anterior a esta entrega. Vira cartão.

### Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: anotar e conferir entrega de outro pedido passam | CT-01, CT-02 | raiz local, pasta de controle, worktree, outro pedido também protegido | passou |
| CA-2: no próprio pedido seguem recusados, com mensagem clara | CT-03, CT-05 | id, caminho, maiúscula, link, raiz trocada, forma da linha | falhou (A1); mensagem com ressalva (A2) |
| CA-3: só o caso aprovado muda de resposta entre a base e o head | CT-02, CT-05 | todas as respostas diferentes | falhou (A1) |
| CA-4: nenhum teste deixa de rodar | CT-04 | diff dos testes | passou |

### Cenários e resultado real
Base `404b935623a3`, head `d321aca02346`. Projetos, HOME e pedidos descartáveis.

- **CT-01, testes do diff:** `tests/test_conformidade_i227.py`, 16 testes verdes. Fatias de fixtures 2 a 4 e cobertura das fatias: verdes, com subtestes pulados pelo próprio teste; a fatia 1, verde.
- **CT-02, comparação base × head:** 258 casos (198 linhas distintas, seis disposições de arquivos e cinco papéis). Base/head: 13 aceitos nos dois, 197 recusados nos dois, 48 recusados só na base, nenhum recusado só no head. Nas 48, as executadas com a ferramenta real não mudaram o pedido de exemplo nem perderam linha. Essa matriz não pegou o A1.
- **CT-03, recusa no próprio pedido:** pelo id, caminho, maiúscula, opção repetida, raiz trocada, redireção e encadeamento, recusado nas duas versões.
- **CT-04, CI no head:** suíte 10/10, instalação, catraca (conferência) e as duas specs de mutação com sucesso (`gh pr checks 2085`). `parecer-review` e `parecer-seguranca` são vereditos de outros portões, não checks de CI.
- **CT-05, sondas da condição da exceção:** o A1 foi localizado depois de ler o parecer de segurança publicado no PR, que aponta a linha sem dar a forma. A forma e o efeito foram reproduzidos aqui: a base recusa, o head aceita e o pedido de exemplo protegido muda.

### Vermelho antes do verde (1.ª rodada)
```
vermelho: base=404b935623a3 head=d321aca02346 módulos=test_conformidade_i227 (restrito por --modulos)
revertidos à base: changelog.d/v052-conformidade-i227.md, docs/hooks-fixtures.md, hooks/conformidade.py
contagem: não prova (passa na base)=12; prova (asserção)=4
```
Os 12 que passam na base são contraprovas de recusa.

### Mutação (1.ª rodada)
`bin/forge-mutante --cobertura --base 404b935623a3`: as 12 linhas de condição mudadas saem `coberta`. A morte dos mutantes vale pelos dois checks "mutação (specs do diff)" do CI no head. Nenhum mutante cobre a condição que faltava no A1.

## Revalidação no head 7e4c0b4d066a

**Veredito:** aprovado. O A1 está fechado e o conserto não trouxe defeito de comportamento. Escopo: só o delta de `d321aca02346` a `7e4c0b4d066a` (hook, teste, duas specs de mutação e fragmento do changelog).

**afrouxamento real: sim, só o caso aprovado pelo dono** (decisão de 30/12 15:24, item 8, I-227): o `forge-check anotar` e o `forge-check entrega --pedido` de outro pedido deixam de parar na linha protegida do pedido de exemplo. Nenhum outro controle fica mais fraco em relação à base nas linhas sondadas. Em relação ao head anterior, o hook só passou a recusar mais.

- ci: 7e4c0b4d066a2885120e48b4a5975a839e2f4b36 verde

## Achados
- A2 (recomendado) hooks/conformidade.py:3172 · segue aberto, igual à base: na recusa do próprio pedido, o "Corrigir:" sai cortado antes da orientação; já registrado em ideias.
- A3 (recomendado) hooks/conformidade.py:1882 · a função ainda dá o destino por provado com certa forma de variável antes do programa, ao contrário da docstring; sem efeito na resposta do hook, igual na base e no head. Ajustar a condição ou o texto.

### Situação dos apontamentos da 1.ª rodada
| Apontamento | Situação no head novo | Evidência |
|---|---|---|
| A1 (bloqueante) | fechado | 30 linhas que o head anterior aceitava e a base recusava voltam a ser recusadas; base e head novo respondem igual nelas |
| A2 (recomendado) | aberto, fora do delta | repetido no bloco acima |

### Critério → teste → resultado (revalidação)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: anotar e conferir entrega de outro pedido passam | CT-06, CT-07 | `forge-check` pelo nome, caminho e aspas | passou |
| CA-2: no próprio pedido seguem recusados | CT-06, CT-07 | programa que abre a linha | passou; mensagem com ressalva (A2) |
| CA-3: só o caso aprovado muda de resposta entre a base e o head | CT-07 | todas as respostas diferentes | passou |
| CA-4: nenhum teste deixa de rodar | CT-08 | diff dos testes e das specs | passou |

### Cenários e resultado real
- **CT-06, teste do diff:** `tests/test_conformidade_i227.py` no head, 17 testes verdes (rodada do vermelho, coluna H).
- **CT-07, sondas variando o programa que abre a linha:** duas rodadas, base × head anterior × head novo, em projeto descartável. A 1.ª, 234 linhas: base → head novo, 33 passam a ser aceitas, todas com o próprio `forge-check` pelo nome ou pelo caminho (aspas e grafias equivalentes inclusas), e nenhuma passa a ser recusada; head anterior → head novo, nenhuma diferença. A 2.ª, 64 linhas com outro programa no começo: base → head novo, nenhuma diferença; head anterior → head novo, 30 voltam a ser recusadas.
- **CT-08, testes e specs:** o diff acrescenta um teste e um mutante e não apaga nem enfraquece teste. Um mutante antigo passou a apontar outro teste, e o CI confirma que ele segue morrendo.

### Vermelho antes do verde (revalidação)
```
vermelho: base=d321aca02346 head=ea8703912737 módulos=test_conformidade_i227 (restrito por --modulos)
revertidos à base: changelog.d/v052-conformidade-i227.md, docs/qa/v052-conformidade-i227.md, hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v052-conformidade-i227-2.json, tests/mutantes/v052-conformidade-i227.json, tests/test_conformidade_i227.py
tests.test_conformidade_i227.OutroPedido.test_so_o_forge_check_prova_o_destino · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=16; prova (asserção)=1
```
O head da rodada é o commit local do parecer da 1.ª rodada sobre `7e4c0b4d066a`, com o mesmo código.

### Mutação (revalidação)
```
base=d321aca023461c1d8d042ac9ab4fe5c15a9e993a
coberta · hooks/conformidade.py:1882
```
A única linha de condição mudada tem mutante declarado; a morte vale pelos dois checks "mutação (specs do diff)" do CI no head.

### CI no head
`gh pr checks 2085`: suíte 10/10, instalação, bateria, catraca (conferência) e as duas specs de mutação com sucesso. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

### Automatizado
Nenhum teste novo neste commit: o teste do A1 veio com a correção.
