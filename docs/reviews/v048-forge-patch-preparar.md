---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-patch-preparar
commit: 8481ef0666bca6b664e12e205d6e6ba0cc135c2c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048, forge-patch preparar (C1 de ARQUIVO-TRAVADO-APROVA-COM-COMANDO, E13.53)

1ª rodada completa no head 8481ef06 (base 9479650b), cópia própria de revisão. Lidos `bin/forge-patch`, `bin/forge_patch.py`, `tests/test_forge_patch.py`, as três specs de `tests/mutantes/`, o fragmento de `changelog.d/` e a linha do `docs/indice-forge.md`, contra o desenho `docs/arquitetura/arquivo-travado-aprova-com-comando.md` (seções 3, 5, 8 e critério de parada).

## Achados
- A1 (bloqueante) tests/test_forge_patch.py:57 · CI vermelho no 8481ef06 (suíte 1/5): `test_reval_delta` acusa `README.md` citado 3 vezes neste teste (:57, :145, :220) e a lista diz 0. Troque o arquivo livre da fixture por um nome fora de TEXTO ou registre-o em CITACOES_CONHECIDAS.
- A2 (bloqueante) tests/test_hooks.py:4055 · CI vermelho no 8481ef06 (suíte 1/5): a guarda C-1 acusa a chamada nova de `escrita_barrada` em bin/forge_patch.py:94. A decisão é do parecer de segurança (A4 dele): exceção só para `bin/forge_patch.py`, com o motivo citando aquele parecer.
- A3 (bloqueante) bin/forge_patch.py:95 · guarda sem teste do ramo de falha: tirar `or barrada[3:] in (NAO_CONFERIDA, NAO_VERIFICAVEL)` deixa os 26 testes verdes (S1); com a política ilegível, qualquer arquivo passaria como travado. Falta um teste com a política inválida que recuse.
- A4 (bloqueante) bin/forge_patch.py:91 · mais três operandos de guarda sem teste do ramo de falha, que sobrevivem (S2): `com_controle(nome)` (:91), partes vazias, `.` e `..` (:92) e `com_controle(motivo)` (:108). Um teste de comportamento para cada um (qa-testing, Mutantes declarados).

## Sondas
- S1 · `bin/forge_patch.py` com `barrada is None or barrada[3:] in (...)` trocado por `barrada is None`; `python3 -m unittest tests.test_forge_patch` · espera: falha · obtido: OK (26 testes)
- S2 · retirados um por vez `or fc.com_controle(nome)`, `or any(p in ("", ".", "..") ...)` e `or fc.com_controle(motivo)`; mesma suíte · espera: falha em cada · obtido: OK nos três

## Parecer
**Reprovado.** O C1 faz o que o corte pede e só isso: confere patch e cópia em modo seco, grava a ficha com `x` (cabeçalho mais o patch byte a byte) e imprime o comando único do dono com o `forge-patch` da cópia vigente e o sha256 da ficha inteira. Não aplica nada; o `aplicar` fica para o C2. Tamanho dentro do H1: 148 linhas de código (`bin/forge-patch` 8 e `bin/forge_patch.py` 140), um comportamento. O código reaproveita o `NUNCA_PATCH_DO_DONO`, o `pedido_para_anotar` e a `escrita_barrada` da política vigente em vez de duplicá-los, usa a pasta pelo `pwd` e não pelo `HOME`, e o git com os `-c` do desenho. Commit único, mensagem em Conventional Commits, fragmento de changelog presente.

- **CI:** o run do 8481ef06 está vermelho na suíte 1/5, com duas falhas (A1 e A2). As partes 3, 4 e 5, a instalação e as baterias passaram; a parte 2 ainda rodava na leitura. Sem CI verde não há aprovação, e o SHA não foi rerrodado.
- **Testes à mão (só o diff):** `python3 -m unittest tests.test_forge_patch` deu 26 OK. Com `python3 -I`, como está no oráculo do desenho, o módulo `tests` não carrega, porque `-I` tira a pasta corrente do caminho; isso é do oráculo, não do PR. Os 24 mutantes declarados (M1 a M24, `--processos 1`) morreram, e o `forge-mutante --cobertura --base 9479650b` cobre toda linha de guarda mudada. A cobertura é por linha, então ela não pega operando sem teste numa linha que já tem um mutante: é o caso de A3 e A4, achados por leitura e provados pelas sondas.
- **Regra "cópia de outro repositório" lida como `--copia` na raiz:** a conferência de `--show-toplevel` igual ao `realpath` prova só que a cópia é a raiz de algum repositório. Ela não prova que o repositório é o do pedido: um `git init` sob `wt/` passa. Assim a leitura não cumpre o critério `copia-forjada` do desenho. Concordo com o A1 do parecer de segurança e não abro achado duplicado; a correção mínima proposta lá (diretório comum ou `origin` normalizado igual ao de uma raiz de sessão registrada) cabe no C1.
- **Cabeçalho da ficha:** reproduzi a injeção de linhas `Head:` e `Arquivos:` por quebra de linha no nome da cópia. É o A3 da segurança, que fica lá como recomendado. Como o motivo e os arquivos já recusam caractere de controle, a correção é a mesma linha de `com_controle` sobre a cópia e entra barata nesta volta.
- **Desenho × entrega:** as specs de mutante se chamam `v048-forge-patch-preparar*.json` e não `v048-forge-patch-1.json` como na seção 8. É só o nome e não muda nada.
