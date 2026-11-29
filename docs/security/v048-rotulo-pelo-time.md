---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-pelo-time
commit: e2d90cc688db5e78cd39ce9a49ff7899fda1c73a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 1000, ROTULO-PELO-TIME, 1ª rodada)

Escopo: diff `03eeb589..e2d90cc6` (R-LIMITES, conferência da entrega, invariantes, teste, fragmento do changelog). A decisão do dono de 29/11 (opção A) não está em revisão. Revisei se o texto deixa ao time um caminho para pôr o rótulo na `main` ou sem as três revisões no head, e o que a ferramenta precisa conferir. A decisão diz "com a ferramenta conferindo isso", e isso é requisito.

Gatilhos: regra protegida afrouxada (R-LIMITES, `R-CONTRIB`), exceção da catraca (rótulo `afrouxa-regra`), invariantes de `tests/config.json`.

Texto: na `main`, a proibição vem antes da exceção (o teste confere a ordem), e as invariantes novas cobrem as duas metades. Os quatro comentários tirados de R-LIMITES não são regra e não mudam nada na segurança. O defeito está na ferramenta, que não acompanhou o texto.

## Achados
- A1 (bloqueante) tests/catraca.py:2014 · O PR homolog→main herda o rótulo de PR mesclado (S-16) se o ator é o login do dono, que é a conta do time. Rótulo do time na develop libera a catraca da main sem o dono rotulá-la, contra "na main, o rótulo continua só meu".
- A2 (bloqueante) hooks/conformidade.py:3650 · gh_rotulo só confere a conta (S1). Não lê a base nem o head do PR e não roda forge-check pr. Com a conta do dono, o time rotula PR da main ou sem as três revisões no head, e o hook deixa. A decisão pede a ferramenta conferindo.
- A3 (recomendado) skills/briefs-e-conferencia/conferencia-da-entrega.md:17 · Texto pede review, QA e segurança, mas forge-check pr aprova pelos pareceres da classe. PR de classe sem segurança passa sem o parecer de segurança. Exija os três tipos (EXIGIDOS em bin/forge_autorizacao.py:43) com commit igual ao head.
- A4 (recomendado) docs/regras/R-LIMITES.md:54 · R-LIMITES diz que o time "aplica e renova", mas a skill só trata a renovação ("quando um envio derruba"). Na 1ª aplicação, não está escrito que é preciso registrar o forge-check pr no Histórico antes de aplicar. Estenda a condição às duas.
- A5 (recomendado) docs/regras/R-LIMITES.md:54 · "o PR da main lista toda regra afrouxada" depende só do texto. O R3 da Emenda ROTULO-PELO-TIME (ADR 0018:211), que adia o efeito do time até a catraca conferir a lista, não existe na catraca. Confira a lista no PR da main ou atualize a emenda.

## Sondas
- S1 · `gh pr edit 1001 --add-label afrouxa-regra` no hooks/conformidade.py da branch, sessão do Forge, gh falso que responde o login do dono e registra as chamadas · espera: ler base e head do PR e o parecer no head · obtido: rc=0, só `gh api user --jq .login`

## Detalhe dos achados
**A1.** Evidência: `tests/catraca.py:2012-2014` (`PROMOCOES` inclui `("homolog", "main", False)`), `liberado_por_pr_mesclado` (`tests/catraca.py:1879`) e `linha_do_rotulado`/`rotulo_do_dono` (`tests/catraca.py:1735`). Para eles, "do dono" quer dizer ator do evento igual a `dono` em `tests/config.json` (`rodrigo-isensee`). `gh api user` nesta máquina devolve esse mesmo login, que é o do time. Caminho: o time rotula um PR da `develop` que mexe em arquivo protegido, como o texto novo permite. A versão sobe para a `homolog` e depois para a `main`. Na catraca do PR da `main`, as violações "mudança em <arquivo>" ficam cobertas pelo rótulo herdado, e o check fica verde sem o dono ter posto o rótulo na `main`. O `bin/forge-fechar:1615` ainda avisa que "o PR da main vai pedir o mesmo rótulo ao dono", o que deixa de ser verdade. O merge segue só do dono (`R-MAIN`), mas o sinal "catraca verde = nada afrouxado sem mim" passa a mentir. Severidade: média. Correção mínima (uma das duas):
- (a) Tirar a herança S-16 quando a base é `main`. O PR da `main` passa a exigir o próprio rótulo, posto depois do último push, e na `main` só o dono o põe. A herança segue valendo para `develop`/`promocao/*` → `homolog`.
- (b) Na `main`, herdar só o rótulo coberto por autorização `rotulo-afrouxa-regra` gravada (ADR 0018) para o PR de origem.

Esforço: P (a) ou M (b). Dono: `tech-lead` (catraca), com teste no `qa-engineer`.

**A2.** Evidência: `hooks/conformidade.py:3650-3666`. `gh_rotulo` chama só `exigir_dono`, que compara a conta do `gh` com o dono, e a S1 mostra que nenhuma outra leitura acontece. Caminho: um agente na sessão do Forge (conta do dono) roda `gh pr edit <n> --add-label afrouxa-regra` em PR da `main`, ou em PR da `develop` cujo head mudou depois das revisões. O hook deixa passar, e a catraca aceita o rótulo como do dono. A barreira fica só no texto, que é justamente o que a decisão pediu para a ferramenta conferir. Severidade: média. Correção mínima no hook, quando o comando aplica `afrouxa-regra`:
- ler `baseRefName` e `headRefOid` do PR (`gh pr view <n> --json baseRefName,headRefOid`);
- base `main`: barrar, salvo autorização `rotulo-afrouxa-regra` ativa para `pr:<n>` (ADR 0018; o dono pela interface web não passa pelo hook);
- base `develop` ou `homolog`: exigir os pareceres `review`, `qa` e `revisao-seguranca` aprovados com `commit` igual ao `headRefOid` (o `forge-check pr <pedido>` nesse head) e barrar sem eles;
- outra base, PR ilegível ou erro de leitura: barrar (falha fechada).

Alternativa aceitável nesta rodada: uma linha no texto dizendo que a exceção do time só vale depois do merge do cartão que faz o hook conferir isso, como a Emenda ROTULO-PELO-TIME fez com o R3, com o cartão aberto. Esforço: M. Dono: `tech-lead` (hook), com casos de abuso no `qa-engineer`: base `main`, head novo sem parecer, classe sem segurança, base ilegível.

**A3 a A5.** São texto e ferramenta de apoio, sem caminho próprio além de A1 e A2. A3 deixa a ferramenta da A2 sem critério fixo para "três revisões". A4 deixa a 1ª aplicação sem o registro prévio no Histórico. A5 deixa a lista da `main` sem conferência e a ADR 0018 contraditória com o texto novo. Severidade baixa. Dono: o autor (texto) e o `tech-lead` (catraca, no caso da A5).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código (hook, catraca, `forge-fechar`, `forge_autorizacao`) e a sonda local S1 com um `gh` falso, sem rede. Os pedidos de leitura do PR (`gh pr view`, `gh pr checks`) foram só leitura. CI do head `e2d90cc6` na hora do parecer: catraca, bateria (pareceres, passos) e instalação verdes; suíte 1-5, bateria 3.14 e verificações longas pendentes. Não afirmo CI verde. Sem varredura de segredos ou dependências: o diff é só texto e teste.
