---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-texto
commit: e2d57623d759da2a9f40a19c737e291c71e0790c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1307, `--cobertura` por hunk no texto que não é Python, E1.905)

Primeira rodada, diff inteiro contra a `develop` (Base-sha 9fa2c149) no head e2d57623; depois dele, na branch, só o commit do parecer de review (c7b22e7a, fora do código).

Gatilhos: analisador de entrada (controle do Forge: `bin/forge-mutante --cobertura`, checagem do autor).

## O que conferi
- rc: as linhas de `analisar_texto` são `Informativa`; `movidas` só reescreve `apagada` e devolve o resto como veio, então o rc (`bin/forge-mutante:1041`) ignora só a linha de texto. Antes, o mesmo arquivo saía `não coberto` (também fora do rc): o delta não afrouxa a cobertura do Python nem desvia um `.py` para o ramo de texto (`eh_python` não mudou).
- Os 7 ataques da seção A2 do lote, cada um com teste em `Cobertura`; rodei os 9 testes novos ou mudados e o vizinho `test_nao_coberto_aparece_e_teste_doc_e_arquivo_removido_ficam_fora`, um por vez, `FORGE_SUITE_PROCS=1`: todos OK.
- Os 3 testes com esperado mudado mantêm entradas e o rc (0, 1, 1); só a linha `não coberto` virou a linha do hunk, que é o cartão; nenhum caso tirado. O M113 realinhado segue morto pelo teste de shell (sem o `continue`, o shell iria ao `ast` e sairia rc 2).
- Sondas próprias num repositório temporário: `\0`, fora do UTF-8, `\r` solto e removido seguem `não coberto`; U+2028 no conteúdo some (o `split()` o trata como espaço); U+2028 no caminho passa (A2); `de` repetido sai `coberta` (A3); 20 mil hunks com 16 mutantes no mesmo arquivo: 57 s, contra resposta imediata na base (A1).
- CI do PR: todos `pass` (suíte 10/10, instalação, verificações longas, catraca), pendente só `bateria (espera parecer)`.

## Achados
- A1 (recomendado) bin/forge-mutante:810 · `find` e `count` do `de` sobre o arquivo inteiro rodam por hunk × mutante: 20 mil hunks e 16 mutantes levam 57 s (antes, imediato); sem teto de tempo no ramo de texto. Calcule a faixa de linhas de cada mutante uma vez por arquivo, antes do laço dos hunks.
- A2 (recomendado) bin/forge-mutante:789 · não explorável: a linha é Informativa e nenhum consumidor lê a saída por `splitlines`. U+2028/U+2029 (categoria Z, não C) no caminho passam por `sem_controle`; quem parte por `splitlines` lê uma linha `coberta` forjada. Trocar também Zl e Zp por `?`.
- A3 (recomendado) bin/forge-mutante:810 · não explorável: o `--conferir` sai 1 no mesmo `de` e o `mutar` o recusa. Com `de` repetido no arquivo, o texto sai `coberta` pela 1.ª ocorrência, enquanto a ajuda diz que cobrir pede `de` único; tratar 2+ ocorrências como não cobre.

## Sondas

## Detalhe dos achados
- A1: caminho: o autor de um PR (ou um diff grande legítimo) faz a checagem do autor e a do revisor que a roda travar por minutos; não entra no CI (o `--cobertura` só aparece no PQ do autor). Severidade baixa. Correção mínima: mapear `(espec, m) → (ini, fim)` uma vez por arquivo fora do `for _velho, novo in hunks`, mais um teste de tempo com muitos hunks. Esforço P. Dono: tech-lead (autor do PR).
- A2: severidade informativa; correção: `unicodedata.category(c)[0] == "C" or c in "  "`. Esforço P. Dono: autor do PR, pode ir no A3.
- A3: severidade informativa; correção: `texto.count(m["de"]) == 1` como condição de cobrir. Esforço P. Dono: autor do PR, pode ir no A3.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredores de segredo, de workflow e de dependências ausentes do PATH: lacuna registrada; o delta não toca workflow, dependência nem segredo. Revisão estática e sondas locais.

## Parecer
Aprovado no head e2d57623, sem bloqueante: o rc não muda e o texto só informa. A1 volta ao autor e é corrigido antes do merge (`R-SEGURANCA`); A2 e A3 ficam abertos por `não explorável:`.
