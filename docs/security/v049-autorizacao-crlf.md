---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-autorizacao-crlf
commit: 72fa3db8f264085fbb26d8a3b3930657c63d153f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.105, PR 1167, AUTORIZACAO-FRENTE-CRLF)

Diff `629e298e..72fa3db8` lido: `bin/forge_autorizacao.py:256` (protegido; uma linha), `tests/test_autorizacao.py:387-401`, spec de mutantes e fragmento. Os commits depois do head (`36930e6f`, `245e9b21`) só tocam `docs/reviews/` e `docs/qa/`.

## Gatilhos
Gatilhos: controle do Forge que lê a autorização (arquivo protegido), analisador de entrada (frontmatter de parecer).

## Verificação
- ci: 72fa3db8f264085fbb26d8a3b3930657c63d153f verde
- Runs do head `72fa3db8`: CI 47259440955, Catraca 47259441115, Obsoletas 47259440917, todos `success`. Suíte inteira não rodada aqui (ordem do dono).
- `python3 -m unittest tests.test_autorizacao.Frente`: 5 testes, OK.
- Mutantes (`forge-mutante tests/mutantes/v049-autorizacao-crlf.json`, carga 3,9): M1, M2 e M3 morreram (`bin/forge_autorizacao.py:256`).

## Análise (família: fim de linha no frontmatter)
- Forja por `\r` solto (`parecer: reprovado\rparecer: aprovado`): fica num valor só, `reprovado\rparecer: aprovado`, que não é `aprovado`; `fora_do_revisado` (`bin/forge_autorizacao.py:224`) recusa. Sondado em LF e em CRLF; o teste do ataque está em `tests/test_autorizacao.py:400`. O inverso (`aprovado\rparecer: reprovado`) também não é `aprovado`: falha fechada.
- `\v`, U+2028 e NEL (`\x85`) não quebram linha (sondado; M3 prova a fronteira contra quebrar em todo separador).
- `\r\r\n` no topo, BOM antes do `---` e CRLF sem fecho seguem `{}`, e `fora_do_revisado` barra com "Parecer sem cabeçalho legível" (`bin/forge_autorizacao.py:221`).
- Coerência com o leitor do CI: `ler_frontmatter` (`bin/forge-check:260`) já lia CRLF tirando o `\r` do fim do valor e também deixa o `\r` solto dentro do valor; a frente passa a ler o mesmo, sem abrir caso que o `forge-check docs` recuse por fim de linha.
- O que muda de veredito: o parecer em CRLF, antes recusado por ilegível, agora vale pelo que diz; um CRLF `reprovado` segue barrando, só o `aprovado` legítimo passa. Nenhum caminho novo para ler `aprovado` onde o texto visível e o leitor do CI dizem outra coisa.
- Fora do delta, preexistente em LF: chave repetida na frente vale a última (`dict`), enquanto o `ler_frontmatter` a acusa como erro; a troca de CRLF não abre isso (o mesmo texto em LF já lia assim). Vai a ideias (ordem do dono: recomendado não explorável).

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas na biblioteca padrão contra `frente`, teste da classe `Frente`, forge-mutante da spec do item; suíte inteira pelo CI do head.
