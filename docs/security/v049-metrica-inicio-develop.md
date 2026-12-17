---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-metrica-inicio-develop
commit: a652760660440012e54c57869965e12d2623aad7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049, E1.2602 (PR 1564, revalidação da volta 1)

## Gatilhos
Gatilhos: ferramenta de `bin/` que lê entrada não confiável (assunto, datas e pais de commit do git, nomes de tag).

## Achados

## Sondas

## Detalhe dos achados
**Delta lido** (`forge-check parecer delta`): só `bin/forge-contador` no domínio (docstring, `RAMO_FORA`, `try` no t0, `if frag`); testes e specs de mutação fora do domínio, lidos só no caso do A1.

**A1 anterior (recomendado): corrigido.** `bin/forge-contador:134-137` captura o `ValueError` do t0 e devolve `não medido (data ilegível)`; o item conta em `nao-medidos`, o resto da métrica segue. Sonda local com o head (repositório descartável, commit cru por `hash-object --literally`, merge `Merge pull request #7 from o/feat`): fuso `+2500`, `+9959` e `-2500`, ano 10000 e ano 3170843 (timestamp enorme) saem todos `inicio: #7 não medido (data ilegível)`, rc=0, sem traceback; controle com `+0000` em 2020 mede normalmente. Teste: `tests/test_forge_contador.py:683` (`test_data_do_autor_ilegivel_nao_e_medido`).

**Resto do delta, sem achado:**
- `RAMO_FORA` (`bin/forge-contador:24`): continua sem quantificador aninhado; cada tentativa de `[\w.]*` para no próximo `/` ou `-`, que é onde começa a seguinte, então é linear. Sonda: assuntos de 180 a 200 mil caracteres (`-release-1` repetido, `release-` sem dígito repetido, `1.` repetido) casam ou falham em até 6 ms. Classificação: `release-0.50.0` e `v049-release-0500b` fora; `release-notas`, `release-fix-x` e `main-x` são item. Só integridade da medida, sem caminho de segurança.
- `if frag and ...` (`bin/forge-contador:174`): só tira a divergência falsa com 0 fragmentos; não muda entrada nem saída sensível.
- O que estava limpo no parecer anterior (git em lista de argumentos, sem escrita, saída sem byte de controle) não foi tocado pelo delta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do PR no head a6527606 (run 49942830833, concluído com sucesso): suíte 10/10, instalação, mutação (as quatro specs do diff) e bateria (verificações longas) verdes; `bateria` espera este parecer. Local: `tests.test_forge_contador` 73 testes OK. Ferramentas: gitleaks, Semgrep e zizmor ausentes no PATH (lacuna; o delta não toca workflow nem traz segredo, conferido na leitura).
