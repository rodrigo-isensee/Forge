---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-papel-sem-bash-texto
commit: 8e5483a3259bb995a088268facde6ba26f4b7aad
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2411, PR 1538, corte C06)

Gatilhos: controles do Forge (texto de agente: prova por arquivo para papel sem Bash, R-PROVA).

- ci: 8e5483a3259bb995a088268facde6ba26f4b7aad verde

## Escopo lido
Diff de 92464bcc a 8e5483a3: `agents/software-architect.md`, `agents/ux-designer.md`, `changelog.d/v049-papel-sem-bash-texto.md`, `tests/test_papel_sem_bash_prova.py` e `tests/mutantes/v049-papel-sem-bash-texto.json`. O commit 8ab83946, depois do Revisar-sha, toca só `docs/reviews/`.

## As frases reescritas não afrouxam controle
- O `tools:` dos dois agentes não mudou e continua sem Bash. A permissão real segue no hook `conformidade` (`hooks/conformidade.json`), que este PR não toca.
- Os IDs de regra citados são os mesmos, com a mesma contagem, antes e depois nos dois agentes (R-DISCOVERY, R-SEGURANCA, R-DECISAO, R-CONFORMIDADE).
- Nenhum texto de `tests/config.json` que estava nos dois agentes sumiu: 14 seguem no `software-architect` e 8 no `ux-designer`, com zero perdidos (comparação por script dos textos de antes e depois).
- Seguem intactos os controles que importam: `gatilhos_seguranca` e `## Critério de parada` no plano, a pergunta "afrouxa?" que vai ao dono, o acionamento do `security-engineer` em mudança sensível, a validação do protótipo só pela frase literal do usuário, o `Grep` contra URL externa no protótipo e a marcação `lido`/`medido` da acessibilidade.
- "leve o requisito de segurança ao plano técnico" virou "leve o requisito ao plano técnico". A frase segue na seção de segurança, logo depois de "acione o `security-engineer` para o modelo de ameaças", então o sentido continua o mesmo.

## A regra nova
`agents/ux-designer.md:30` e `agents/software-architect.md:34`: sem Bash, `PQ-N (cmd)` e `forge-check proximo` viram prova por Glob/Read, relatada como `PQ-N: arquivo (equivalente a <cmd>)`. O portão da prova não muda. Pela R-PROVA, `forge-check entrega` lê o estado real e roda os PQ por conta própria, sem receber o relatório do autor, e o `forge-check pr` barra o merge sem a `entrega conferida`. Nenhuma ferramenta em `bin/` ou `hooks/` aceita o rótulo "equivalente a" como prova (grep sem resultado). Por isso, um relato de equivalência falso não passa no portão.

## Achados
- A1 (recomendado) agents/ux-designer.md:30 · não explorável: a regra (também software-architect.md:34) converte todo PQ cmd em prova por arquivo, sem a saída "não cumprido" da R-PROVA para comando sem equivalente em leitura (ex.: rc de forge-check docs); o portão forge-check entrega reconfere sozinho.

## Sondas

## Detalhe dos achados
A1. Evidência: `agents/ux-designer.md:30` e `agents/software-architect.md:34`. Caminho: o agente sem Bash recebe `PQ-N (cmd): forge-check docs --base develop · espera: rc=0`, lê alguns arquivos e relata "equivalente". O relato parece prova sem ser, mas o Jarvis confere pela ferramenta, que roda o PQ sozinha. Fica só o custo de uma volta. Severidade: baixa. Correção mínima (interina, até o gerador parar de pôr PQ cmd no brief de papel sem Bash): acrescentar "sem equivalente em leitura, `não cumprido`" à linha nos dois agentes. Esforço: P. Dono: tech-lead (autor do corte). Por ser `não explorável:`, vira cartão e não segura o merge.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, comparação por script dos textos de `tests/config.json` e dos IDs de regra antes e depois, `tests/test_papel_sem_bash_prova.py` (4 testes, OK) e o CI do Revisar-sha (run 49642895985: 20 jobs com sucesso e 5 pulados, que só rodam em push na develop). Não foi preciso varredura de segredos nem de dependências: não há código executável novo fora do teste, nem dependência.
