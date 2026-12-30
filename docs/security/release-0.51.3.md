---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.51.3
branch: melhoria/release-0.51.3
commit: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: leva da 0.51.3 contra a main (release-0.51.3 E2.4, PR 2001)

**Aprovado, com uma recomendação não explorável.** Lido o diff de `hooks/`, `scripts/`, `bin/`, `tests/catraca.py`, dos documentos de regra tocados e das notas, de origin/main (34e4738024341f094a1da0c98208dae54402b073) até o `commit:`, mais o corpo do PR. Os 27 PRs da leva têm parecer de segurança próprio, todos aprovados; aqui se julga o conjunto.

- ci: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c verde

afrouxamento real: não. Nenhuma recusa sai sem outra igual ou mais estrita no lugar. Os três pontos que o corpo declara conferem com o código: a leitura do remoto aceita a config do ambiente, mas o endereço é conferido com ela e sem ela (#1986); o modelo de `.env` recusado por engano passa, e o conteúdo segue varrido (#1997); a prova com filtro se declara restrita na saída e no log (#1969). Workflows, `.githooks/`, `docs/regras/`, `agents/`, `skills/`, `hooks/conformidade.json`, `tests/config.json` e `docs/security/aceites/` não mudam.

## Gatilhos
Gatilhos: hooks (`hooks/_comum.py`, `hooks/agentes.py`, `hooks/conformidade.py`, `hooks/parecer.py`), controles do Forge (`bin/forge-check`, `bin/forge_pareceres.py`, `bin/forge-mutante`, `tests/catraca.py`), promoção e fechamento, etapas que apagam cópias (`bin/forge-copia`).

## Achados
- A1 (recomendado) scripts/promover-homolog.py:139 · não explorável: a promoção aceita o endereço ssh curto sem usuário, e o hook de parecer o recusa (bin/forge_pareceres.py:25); os dois levam ao mesmo repositório (reproduzido). Correção: uma só forma aceita, a do hook.

## Sondas

## Regras afrouxadas da versão
Nenhuma. As linhas `afrouxamento real:` dos 81 pareceres da leva dizem "não" ou "nenhum", como o corpo afirma. Arquivos protegidos que mudam, todos sem afrouxamento:

| PR | Arquivo | Afrouxa? | Motivo |
|---|---|---|---|
| #1975 | `bin/forge-check` | não | muda a forma das provas do brief; o modo novo só confere o corpo e diz que o resto não foi conferido |
| #1978 | `bin/forge-check` | não | sai uma frase impressa; quem exige o QA é a classe da entrega |
| #1979 | `hooks/conformidade.py` | não | um comando a mais na lista de gravações do pedido |
| #1983 | `tests/catraca.py` | não | só mensagens; o código de saída é o mesmo, e o aviso não conta como violação |
| #1985 | `hooks/_comum.py` | não | o registro de erros grava em menos casos; a decisão do hook não muda |
| #1986 | `hooks/parecer.py`, `bin/forge_pareceres.py` | não | a forma aceita do endereço fica mais estreita |
| #1989 | `bin/forge-mutante` | não | a conferência nova só troca aceite por recusa |

## Como os PRs se juntam
Pela leitura do código, salvo onde digo que houve sonda.

- **Leitura de rede (#1986, #1987, #1990, #1994):**
  - Sonda, sem rede: 25 formas de endereço no hook e na promoção. Nenhuma que leve a outro repositório passa em um dos dois. A única diferença entre eles é o A1.
  - Sonda: com outro transporte na config da cópia, a leitura que o hook passou a usar falha, e o programa indicado não roda.
  - O #1994 não confere o endereço do projeto, de propósito: cada projeto tem o seu. Recusa o desvio definido na cópia e usa a rede do usuário.
  - A base de objetos (#1990) e a conferência da cópia (#1992) calculam o mesmo caminho de base. A cópia que o `forge-copia` cria com a base segue aceita.
- **Hooks (#1979, #1985, #1992):** ficam em funções separadas. O #1992 registra o erro pelo caminho do #1985; se o registro não grava, a recusa sai do mesmo jeito.
- **Promoção (#1982, #1987, #1995):** a lista com todos os nomes alimenta a conferência estrita do cabeçalho. Arquivo que não se lê, link e submódulo param a promoção.
- **Fechamento (#1981, #1991, #1996):** o recomeço quando a base anda passa de novo pelos pareceres, pelo patch comparado de forma estrita e pelos checks do head novo, uma vez e só com o mesmo PR. O PR já juntado por outra sessão não é juntado de novo.
- **Título do PR da main e catraca (#1996, #1983):** o título leva só os IDs de regra já declarados nos itens. Quem libera segue sendo o rótulo, que a ferramenta não aplica.
- **Contribuição (#1997):** muda só qual arquivo é recusado pelo nome. A varredura do conteúdo não muda.

## Conferência dos pareceres da leva
Refeita por mim sobre os arquivos que mudam da main até o `commit:`: 81 pareceres (27 de review, 27 de QA e 27 de segurança), os 81 com `contrato: 1` e `parecer: aprovado`. A conta confere com a do roteiro e supre, para esta leva, a conferência automática que fica para a versão seguinte. Falta repeti-la com os quatro pareceres da marca, antes da junção.

Os PRs que o dono deixou para a versão seguinte não tocam código desta leva de que ela dependa. Ficar sem eles mantém o comportamento da 0.51.2, sem piora.

## Detalhe dos achados
**A1, severidade informativa, esforço P, dono: `tech-lead`.** Quem usa o endereço curto sem usuário passa na promoção e é recusado depois, no hook, com a correção na mensagem. Não há ganho para um atacante: o servidor e o repositório são conferidos nos dois lugares. Fica para cartão.

## Notas e texto público
O `CHANGELOG.md` e o corpo do PR 2001 não descrevem ponto aberto nem ensinam a contornar controle. A marca muda só versão, `CHANGELOG.md` e fragmentos.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum pedido neste parecer.
- **Recomendações já abertas nos pareceres dos PRs:** #1985 (A1), #1988 (A1), #1990 (A1) e #1995 (A2), todas não exploráveis.
- **Segredos:** nenhuma ocorrência das formas comuns de token e de chave privada nos commits da leva.
- **Lacuna:** as ferramentas de segredos, de dependências, de análise estática e de workflow não estão no PATH.
- **Não verificado:** suíte e mutação à mão (valem as do CI, lidas pelos checks, sem abrir os logs), a contagem da catraca contra a main que o corpo cita e a atualização de ponta a ponta entre as versões.
