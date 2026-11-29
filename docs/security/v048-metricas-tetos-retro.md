---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-metricas-tetos-retro
commit: 7290aaec0155e828abd5c573fa317b3e22c32f35
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (MEDIDA-TETOS-RETRO, E14.486)

1ª rodada no head 7290aaec, PR 1027. Escopo lido: o diff inteiro desde a base 1e2ac345 (`bin/forge-ritmo`, `tests/test_ritmo.py` classe `Tetos`, `skills/kanban-metricas/SKILL.md`, o fragmento do changelog e os dois arquivos de `tests/mutantes/`).

- ci: 7290aaec0155e828abd5c573fa317b3e22c32f35 verde

## Gatilhos
Gatilhos: execução de processo externo com entrada do usuário (a ref de `--desde` chega ao git).

## Achados

## Sondas

## Detalhe dos achados
Sem achado bloqueante nem recomendado. O que foi conferido:

- **Injeção de comando:** `bin/forge-ritmo:66` chama o git por lista de argumentos, sem shell; a ref nunca passa por interpretador. Sonda: `tetos --desde 'HEAD;touch $TMPDIR/pwn'` e `--desde '$(id)'` saem 2 com "ref inválida", sem arquivo criado.
- **Injeção de opção no git:** `bin/forge-ritmo:99` recusa a ref que começa com `-` antes de qualquer chamada ao git (sonda `--desde --output=<arquivo>` sai 2 com a mensagem de uso, nada gravado); `bin/forge-ritmo:101` só a usa como `<ref>^{commit}` em `rev-parse --verify` e como `<ref>..HEAD` no `git log`, que não começam com `-`. O teste `test_uso_errado_sai_2` cobre `--desde --help`.
- **Leitura fora do repositório:** a ref precisa resolver para um commit (`^{commit}`), então `HEAD:../../<caminho>` sai 2 (sonda). Os caminhos lidos por `git show <sha>^:<caminho>` (`bin/forge-ritmo:90`) são as duas constantes de `FONTES_DE_TETOS` e o sha vem do próprio `git log`; nada da entrada vira caminho.
- **Escrita:** o subcomando não grava nada (só `print`); o ramo `tetos` retorna antes de `config_do_projeto` e da gravação do ritmo (`bin/forge-ritmo:130`).
- **Entrada malformada no histórico:** JSON ilegível, raiz não objeto e valor não inteiro (inclusive booleano) viram `{}` ou são descartados, sem exceção (`bin/forge-ritmo:77`, teste `test_json_ilegivel_ou_valor_nao_inteiro_nao_derruba`).
- **Custo:** um `git show` por commit que toca um dos dois arquivos; 300 commits de histórico em 0,7 s.

Observações sem caminho de ataque (proporcionalidade; não são achados): o assunto do commit é impresso como o git o devolve, o mesmo que `git log` já mostra a quem roda no próprio repositório; a marca `afrouxa-regra` é medida da retrospectiva, não portão (nenhum workflow nem hook chama o subcomando), então quem a escreve no assunto sem motivo não ganha acesso, só some de uma lista que o review do PR já confere; `--no-merges` deixa de fora o teto mudado só num commit de merge (a `develop` usa merge commit, ADR 0012, e há merges da `develop` nos ramos), o que é falso negativo da medida, sem ganho para um atacante; a precisão da medida fica com o review (A1 e A2 do parecer do `tech-lead`).

Teste novo rodado localmente: a classe `Tetos` de `tests/test_ritmo.py`, 9 testes, OK. A suíte inteira fica com o CI do head.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: revisão estática e sondas locais com a cópia de revisão; o varredor de segredos e o SAST não estão no PATH deste ambiente (lacuna registrada; o diff não traz credencial nem configuração).
