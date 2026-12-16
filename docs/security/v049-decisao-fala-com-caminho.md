---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-fala-com-caminho
commit: 6d02e10ca3cfe9968176e1b87499ffda546dba40
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 E1.2594 (PR 1566, fala citada pelo caminho)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, conferência de decisões do brief)

Escopo da etapa: três confirmações. (1) A fala citada não vira fonte de decisão: confirmado (a fala não é lida; a linha `DECISÃO DO DONO` gravada dentro dela não entra em `fontes`). (2) Não abre caminho para linha DECISÃO forjada nem leitura fora do pedido: confirmado (nenhuma leitura de arquivo nova; travessia, absoluto e prefixo alheio seguem em `registro citado ausente`). (3) Nome fora da forma do gravador e pasta só de pontos seguem reprovados: a pasta só de pontos sim (`..`, `.`, `...`); o nome fora da forma, não em um caso (A1).

## Achados
- A1 (bloqueante) bin/forge-check:9426 · FALA_CITADA usa `\d`, que em texto casa dígito Unicode: `fala-` com dígitos de largura total (nome que o gravador nunca escreve) passa como `fala citada` e deixa de reprovar (na base reprovava). Requisito da etapa, não explorável (nada é lido). Correção: `[0-9]` no lugar de `\d` e o caso no teste.
- A2 (recomendado) bin/forge-check:10193 · não explorável: a linha sem citação passa igual. A `fala citada` não confere se o arquivo existe: caminho inventado sai com o mesmo aviso de um gravado e pode ser lido como prova pelo conferente. Correção: dizer `(não conferida)` ou marcar `ausente` quando o arquivo não existe na raiz.

## Sondas
- S1 · linha `DECISÃO DO DONO (2026-01-04): "C" · fala docs/pedidos/p/fala-２０２６１２１６-135200-00.md` em decisoes_cobradas · espera: aviso `registro citado ausente` com reprova True · obtido: `decisões: fala citada docs/pedidos/p/fala-２０２６１２１６-135200-00.md ...` com reprova False

## Detalhe dos achados
Sonda executada (estática, local) carregando `bin/forge-check` e chamando `decisoes_cobradas` com um espião em `ler_registro`, 17 entradas na mesma linha de decisão junto de um registro válido `docs/pedidos/r.md`. Resultado: `ler_registro` só foi chamado para `docs/pedidos/r.md` em todos os casos; a fala existente com `DECISÃO DO DONO` dentro nunca entrou em `fontes`. Reprovaram (`registro citado ausente`): `docs/pedidos/../fala-…`, `./`, `.../`, `p/../../../etc/fala-…`, absoluto `/etc/docs/pedidos/…`, prefixo `x/docs/pedidos/…`, `fala-1.md`, `nota-…`, segundos com três dígitos, subpasta. Passaram como informativo: a forma gravada, com `~/.forge-contrib/`, com `:linha`, pasta `..a` (não é só pontos; aceitável), pasta inexistente (A2) e dígitos de largura total (A1). Caractere de controle depois do `.md` não entra no token, e o caminho impresso só tem os caracteres da regex: sem injeção na saída.

A1 · evidência bin/forge-check:9426 e sonda S1 · caminho de ataque: nenhum com ganho (a fala não é lida e a linha sem citação já passaria); é falha de requisito da própria etapa e do comentário do teste (`só o nome que o gravador escreve passa`), regressão contra a base · severidade baixa · correção mínima: trocar os três `\d` por `[0-9]` (ou `re.ASCII` na chamada) e acrescentar o nome com dígito de largura total em `test_fala_fora_do_nome_do_gravador_reprova` · esforço P · dono: o autor do PR (software-engineer).

A2 · evidência bin/forge-check:10193-10194 · caminho de ataque: quem escreve o pedido cita uma fala que não existe; o checador imprime `fala citada` como se fosse a gravada. Não muda a cobrança (a linha continua cobrada como antes), por isso não explorável · severidade informativa · correção mínima: `(raiz / rel).is_file()` só para o texto do aviso, sem ler o conteúdo · esforço P · dono: o autor do PR.

Testes: `python3 -m unittest tests.test_forge.DecisoesCobradas tests.test_forge.AntiDuplicacao` verde (35). CI do head 6d02e10c verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sonda local com a biblioteca padrão; nenhuma varredura externa.
