---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-verde-obrigatorio-ausente
commit: 3fe1081142bd36237c9db83a85c2c6d3c9677858
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 E1.244 (PR 1189, regras do destino não lidas contam como falha)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, portão de merge e da prova do CI)

## Resumo
Diff lido: `bin/forge-check` (checks_exigidos e checks_ruins, linhas 1645 a 1725), testes e mutantes. `checks_exigidos` passa a devolver `(pares, falha)` e `checks_ruins` põe a falha entre os ruins, o que vale para `checks_do_head`, `prova_do_ci` e `ci_verde_no_head` (todos chamam `checks_ruins`, linhas 1694, 1737 e 11798).

Ataques da descrição do PR, conferidos no código:
- A1 (regras sem rede): `gh_json` devolve None, `isinstance(regras, list)` falha e volta a falha (bin/forge-check:1656-1663). Cai.
- A2 (ruleset 404/403): o corpo é objeto, não lista; reprova (1656). Cai.
- A3 (ruleset fora da forma): item sem `parameters`, item que não é objeto ou contexto que não é texto caem no `except` e reprovam (1658-1663). Cai.
- A4 (proteção sem rede): None não é dict; reprova (1671-1673). Cai.
- A5 (proteção 403/404 do token sem admin): só avisa, decisão D-a do desenho. No Forge o piso `CHECKS_EXIGIDOS_DO_FORGE` (1618) segue exigido, então o aviso não reabre o verde falso aqui; num projeto, ficam o ruleset e o merge que o próprio GitHub barra pela proteção clássica. Ressalva no A1 abaixo: o aviso cobre qualquer `message`, e não só o 403/404 de permissão.
- A6 (destino vazio ou fora da forma): a regex recusa e volta a falha com `nome_seguro` (1652-1653). Cai.
- A7 (falha escondida pelo `fora`): a falha entra em `ruins` antes do filtro e não tem nome de check (1716-1717). Cai.

Contextos da proteção que não são texto passam por `str()` (1666): viram exigido que nenhum check casa, o que falha fechado. Texto do erro passa por `sem_controle` e corte, sem injeção de controle na saída.

## Achados
- A1 (recomendado) bin/forge-check:1668 · Qualquer `message` da proteção diferente de `Branch not protected` só avisa: limite de taxa (403), `Server Error` ou `Bad credentials` caem no D-a e perdem os contextos da proteção clássica num projeto. Restrinja o aviso às mensagens de permissão; o resto reprova como não lido.

## Sondas

## Detalhe dos achados
A1 · evidência: bin/forge-check:1667-1670. Sonda executada (fora do bloco, porque não prova bloqueante): com `gh_json` falso devolvendo `[]` para o ruleset e `{"message": "API rate limit exceeded for installation ID 1."}` para a proteção, `checks_exigidos(".", "develop")` fora do Forge deu `([], None)` com só o aviso no stderr. Caminho: o ator "rede ruim" que o próprio PR declara (limite de taxa ou 5xx com corpo JSON na segunda chamada, depois de o ruleset ter sido lido) faz um projeto cujo check exigido está só na proteção clássica ganhar `ci:` verde no parecer e a prova G3-ENTREGA-PELO-CI cumprida com o exigido ausente. O merge em si o GitHub continua barrando, e no Forge o piso cobre; por isso, severidade baixa e recomendado. Correção mínima: avisar só quando a `message` estiver na lista de permissão, que é inteira esta: `Not Found`, `Resource not accessible by integration`, `Must have admin rights to Repository.`. Qualquer outra `message` volta `proteção de <destino> não lida (...)`, com um teste do limite de taxa. Esforço P. Dono: o autor do PR (E1.232).

## Riscos aceitos e ferramentas
Sem risco aceito. CI do head 3fe10811: as 10 partes da suíte, as baterias, `bateria (suíte verde, falta parecer)` e `catraca (conferência)` em pass; `bateria (espera parecer)` aguarda este parecer, e `catraca (espera rótulo)` aguarda o rótulo do dono (ADR 0008). Rodei só os testes novos de abuso (`-k regras -k protecao -k destino`, 11 OK) e a sonda do A1. Não rodei mutante: a carga da máquina passou de 8 durante toda a revisão (pico de 109).
