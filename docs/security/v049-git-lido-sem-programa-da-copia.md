---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 0200078bc868b7e1f9d37019f620f154bab58d2b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: `git_lido` sem programa da config da cópia (PR 1689, E1.3529)

**Reprovado**, por um bloqueante. O PR fecha todas as linhas abertas da sonda E1.3503, mas um caminho ainda executa programa da config da cópia no `ls-remote` e no `fetch`. Quem o achou foi o review (A1 de `docs/reviews/v049-git-lido-sem-programa-da-copia.md`); as minhas iscas não o cobriam, e eu o reproduzi à parte. **O conserto sugerido lá não basta na forma escrita:** ver A1.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, protegido), credenciais do usuário.

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:382 · o nome de transporte liberado (`file`, `ssh`) ainda deixa um apelido da config da cópia virar programa no `ls-remote` e no `fetch`; reproduzido. Zere os apelidos `remote-<nome>` com `!false`: com `false`, sem o `!`, o contorno segue (S1, S2)
- A2 (recomendado) bin/forge_pareceres.py:382 · fora da rede, `none` é um nome liberado, não uma lista vazia: o mesmo caminho do A1 executou no `remote show` (S3), que hoje não tem chamador. Feche junto com o A1, com teste e mutante
- A3 (recomendado) bin/forge_pareceres.py:379 · as chaves `http.*` da cópia seguem valendo na rede, inclusive as que decidem a confiança no servidor: a credencial global do usuário pode ir a um intermediário (reproduzido com credencial fictícia; já era assim na base)
- A4 (recomendado) bin/forge-check:4313 · não explorável: a `branch` do parecer vai ao `fetch` sem prefixo, e um nome iniciado por `-` seria lido como opção; antes, o `publicar` exige PR aberto do próprio repositório com esse nome exato. Use `refs/heads/<branch>`

## Sondas
- S1 · `git_lido` com `ls-remote` e com `fetch`, apelido `remote-file` ou `remote-ssh` na config da cópia (entrada literal nas S1 a S4 do review) · espera: a isca não roda · obtido: rc 128 e a isca rodou nos dois comandos
- S2 · a mesma isca, com `-c alias.remote-<nome>=false` em `SEM_CONFIG_DA_COPIA` e o apelido `false` também na cópia · espera: a isca não roda · obtido: rodou no `ls-remote` e no `fetch`; com `!false`, não rodou
- S3 · `git_lido` com `remote show origin`, transporte e apelido de nome `none` (entrada literal na S5 do review) · espera: a isca não roda · obtido: rc 128 e a isca rodou

## Detalhe dos achados
**A1** · severidade média · esforço P · dono: `tech-lead` (autor).
- Caminho: quem já escreve na cópia grava a config; outro processo com mais acesso (o dono, fora do sandbox) roda o Forge ali e executa o programa. É o mesmo atacante que o item se propõe a barrar, por isso bloqueia, embora o furo já existisse na base.
- Correção mínima: em `SEM_CONFIG_DA_COPIA`, `-c alias.remote-<nome>=!false` para os nomes liberados, `file`, `ssh` e `https`, e para `none`. O `https` não executou, porque o git instalado traz o ajudante dele; entra para o git que não o traga.
- Por que o `!`: sem ele, o valor é de novo um subcomando do git, que a cópia também pode redefinir. Com `!false`, nenhuma forma sondada executou, e o `ls-remote` e o `fetch` legítimos responderam com rc 0.
- Teste: uma isca por nome, mais a do apelido em cadeia (S2), e um mutante que troque `!false` por `false`.

**A3** · severidade média · esforço M · dono: `tech-lead`.
- Mesmo atacante do A1, que ainda precisa controlar um ponto do caminho de rede; ganha a credencial de quem roda. Não executa programa, então está fora do objetivo literal do PR, e o PR não o piora.
- Cabe em fatia própria, junto do desvio de leitura (`insteadOf`, já declarado fora); se ficar fora deste PR, declare-o no corpo.
- Cuidado no conserto: um valor geral por `-c` perde para a chave da cópia com URL, e zerar pelo nome com valor vazio desliga a conferência em vez de ligá-la. O caminho seguro é recusar o comando de rede (128) quando a config da cópia traz chave `http.*` de proxy ou de certificado.

**A4** · severidade baixa · esforço P · dono: `tech-lead`. Está fora do diff; não verifiquei se o servidor aceita um nome de branch assim.

## O que a sonda cobriu
Iscas inofensivas em repositórios e HOME temporários, cada uma rodada no git cru, no `git_lido` da base (1976c763d) e no do head.

| Isca | Base | Head |
|---|---|---|
| `uploadpack`, direto, repetido, por `include.path`, por `includeIf` e pela config da worktree | executa | não executa |
| `core.sshCommand`, também na forma curta de URL | executa | só o `ssh` do PATH |
| `core.gitProxy`, direto, por domínio e por `insteadOf` | executa | não executa |
| `remote.<n>.vcs` e URL com ajudante de nome próprio, achado no PATH | executa | não executa |
| `credential.helper` e `credential.<url>.helper`, contra um servidor https local que pede senha | executa | não executa |
| `core.askPass`, no mesmo servidor | executa | não executa |
| Clone parcial, refs alternativos e repositório nu em subpasta | executa | não executa |
| Transporte de nome liberado com apelido da cópia (A1) | pré-existente, segundo o review | **executa** |

- Submódulo e manutenção automática: não repeti as iscas à mão; rodei os testes do PR, que passam.
- Não dispararam nem no git cru, e por isso não provam barreira: `fetch.bundleURI`, grupo `remotes.<n>`, `credential.<url>` com curinga, pager, `diff.external` e o remoto em arquivo com config plantada.
- Legítimos no head: `ls-remote` e `fetch` com rc 0 e o commit novo presente.

**Afrouxamento real: não.** Nenhuma guarda sai nem enfraquece; as novas só restringem.

## Risco que resta fora deste PR
- **`git()` do `bin/forge-check`:** nos comandos de rede, ainda aceita programas indicados pela config da cópia. Atinge quem roda o Forge numa cópia em que outro escreve, ou de dentro de uma pasta que veio numa branch de terceiro. Severidade média, com o cartão GIT-DO-FORGE-CHECK-EXECUTA-CONFIG já aberto; o A1 e o A2 devem entrar nele. Até lá, rode o `forge-check` da raiz de uma cópia só sua.
- **Desvio de leitura e corrida dos filtros:** declarados fora no PR; seguem abertos.
- **Git antigo:** só o 2.53.0 foi exercitado. No que não conhece `GIT_NO_LAZY_FETCH`, a busca preguiçosa dentro do `fetch` pode seguir a config da cópia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head: os dois runs (51425863303 e 51425863308) concluídos com sucesso, suíte e mutação da spec nova inclusive; pendentes só `bateria` e `catraca`, que esperam parecer e rótulo. Rodei `GitLidoSemProgramaDaCopia` e `GitLidoSemFiltros` (20 testes, verdes). Sem varredura de segredo: `gitleaks` não está no PATH.
- ci: 0200078bc868b7e1f9d37019f620f154bab58d2b verde
