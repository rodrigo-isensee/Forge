---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-quem-grava-texto
commit: e5f4a67868c80ad1fc5ed4c017c374221537c743
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (PR 1539, revalidação da volta E1.2420, E1.2424)

Instância nova do `tech-lead`, diferente da autora (E1.2405 e E1.2420); substitui a da E1.2417, que não pôde ser retomada. Revalidação por delta (H3, `R-REVIEW`).

## Delta lido
`forge-check parecer delta docs/reviews/v049-parecer-quem-grava-texto.md`: intervalo `add4c2d636a5..e5f4a67868c8`, no domínio `agents/qa-engineer.md`, `agents/security-engineer.md`, `tests/mutantes/v049-parecer-quem-grava-texto.json` e `tests/test_parecer_quem_grava_texto.py`. Nada fora dele foi relido.

Palavra a palavra, contra a base `8027294d5ac2` e contra o head aprovado antes:
- `agents/qa-engineer.md:14` · "contrato da API não coberto" voltou, igual à base: o QA automatiza só a lacuna. A1 resolvido.
- `agents/qa-engineer.md:26` · "reporta, indica o dono" (base: "reporta e indica quem corrige"). O QA segue reportando e apontando no relatório quem corrige; "dono" é o termo do time para quem corrige o artefato (`security-engineer`: "o dono do artefato implementa"). Sem mudança de sentido. A2 resolvido.
- `agents/qa-engineer.md:20` e `agents/security-engineer.md:17` · o corte "com a delegação" em "e o conflito vai numa linha do relatório": "o conflito" retoma o rótulo da mesma linha, "Brief e delegação divergem", e não há outro conflito no parágrafo a que se referir. O que o agente faz (linha `Parecer:` manda; sem ela, o envio do brief; o conflito numa linha do relatório, sem adivinhar) é o mesmo. Sem mudança de sentido.
- `agents/security-engineer.md:18` · "(o diff do seu domínio desde o parecer)" voltou, igual à base (corrige o A2 do QA). O resto da linha não muda contra a base.
- Nenhuma outra palavra dos dois agentes mudou no intervalo.
- `tests/test_parecer_quem_grava_texto.py` · `REGRA` acompanha o texto novo; a classe nova prende cada trecho devolvido à linha da instrução que ele limita (exige uma só linha com a marca), não a qualquer lugar do arquivo. Texto de agente não tem ramo a executar; ler o texto é a prova possível.
- `tests/mutantes/v049-parecer-quem-grava-texto.json` · três mutantes novos, um por trecho devolvido, cada `de` único no arquivo (`grep -c -F` = 1 nos três); cada `para` é exatamente o texto cortado que o review e o QA reprovaram.

## Achados anteriores
- A1 (bloqueante): resolvido em e5f4a678.
- A2 (recomendado): resolvido em e5f4a678.
- A3 (recomendado): não tocado na volta; segue aberto e vira cartão nas ideias depois do merge (abaixo).

## Checagens por ferramenta (citadas, sem refazer)
- CI do head (run 49657713415, headSha e5f4a678, completed success): todos os checks concluídos e verdes fora `bateria (espera parecer)`; `mutação (specs do diff)` da spec do PR passou.
- Rodado aqui: `python3 -E -s -m unittest tests.test_parecer_quem_grava_texto tests.test_orcamento_instrucao`, 14 testes, OK. O `bin/forge-mutante` local não rodou (máquina acima do teto de carga, nada executado); vale o job de mutação do CI no mesmo sha.

## Achados
- A3 (recomendado) agents/qa-engineer.md:3 · a descrição segue sem "a partir da especificação" e "planejar e escrever": é o texto que o Jarvis lê para delegar. Não tocado nesta volta; vira cartão depois do merge.

## Parecer
Aprovado: a volta devolve os dois trechos que mudavam o que o `qa-engineer` faz e o "desde o parecer" do `security-engineer`, presos por teste e mutante, e o corte "com a delegação" na linha nova não muda o sentido. CI do head verde.

- ci: e5f4a67868c80ad1fc5ed4c017c374221537c743 verde
