---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-comando-com-pasta-texto
commit: 4dcb3388e6747f6ac50098911014c62b1752d227
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, comando numa cópia com a pasta no próprio comando (PR 1537, corte C09)

Etapa E1.2404 do pedido v049, 1ª rodada, no head `4dcb3388`. O delta sobre a `develop` (`92464bcc`) tem 4 arquivos:
- `skills/checagem-do-brief/por-tema.md:7`, o item novo "Comando numa cópia";
- `tests/test_brief_comando_com_pasta.py`, um teste de texto;
- `tests/mutantes/v049-comando-com-pasta-texto.json`, a spec de mutantes do item;
- `changelog.d/v049-comando-com-pasta-texto.md`.

Gatilhos: controle do Forge (skill de checagem do brief, que diz ao Jarvis como redigir comandos de cópia).

## O item não afrouxa controle
O item só acrescenta uma exigência ao brief: o comando numa cópia leva a pasta no próprio comando. Não remove nem reescreve outro item de `por-tema.md` (o diff é uma linha adicionada). O diff não toca hooks, `tests/config.json`, `docs/regras/`, workflow nem `docs/security/aceites/`.

## As duas formas não escapam da cópia
- `git -C <cópia>` e `cd <cópia> && <comando>` são formas que os hooks já modelam. A `conformidade` resolve o `-C` do git (`hooks/conformidade.py:5150`, `:3185`, `:3273`) e o `cd` na mesma linha (`hooks/conformidade.py:4809-4812`, cópia de `wt/` por caminho literal; subida por `..`, `cd -`, `pushd` e afins em `SUBIDA_NO_TEXTO`). A guarda de parecer também lê o `-C` (`hooks/parecer.py:105`, `:440`). Ensinar essas formas não abre caminho que o hook não confira.
- O item corrige um risco real de integridade: um `cd` em chamada separada não vale, e o comando seguinte rodaria na pasta de partida, na cópia principal. Prender a pasta no comando reduz esse risco.
- O texto não manda calar saída, contornar hook, usar `--no-verify` nem tocar `.git/config`. A forma genérica `<ferramenta> -C <cópia>` vale para ferramentas cujo `-C` troca a pasta. O exemplo concreto é o do git, e o lançador `env -C` também é modelado (`hooks/conformidade.py:2426-2435`).

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Rodei localmente neste head: `tests.test_brief_comando_com_pasta`, 2 testes, OK. Li o diff inteiro e os trechos dos hooks citados acima.

Lacuna: `gitleaks` está fora do PATH. O diff é só texto e teste, e a leitura direta não mostra token nem chave.

CI no head `4dcb3388` (runs 49641052696 e 49641151567): as 10 partes da suíte, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)`, `teto de pulados`, `instalação`, `mutação (lista das specs)`, a mutação da spec do diff, `árvore já provada na develop` e `catraca` estão verdes.

- ci: 4dcb3388e6747f6ac50098911014c62b1752d227 verde
