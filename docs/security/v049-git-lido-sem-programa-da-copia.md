---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 53f69a646735fdec0967ff7b32c9f64057ebe050
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: `git_lido` sem programa da config da cópia (PR 1689, E1.3581, volta 1)

**Reprovado**, por um bloqueante novo. A volta 1 fecha o A1 e o A2: o apelido `remote-<nome>` não executa mais, nem em cadeia. Mas outra forma de apelido, `credential-<nome>`, ainda executa programa da config da cópia no `ls-remote`, no `fetch` e na `lista_fechada`. O autor a relatou; eu a reproduzi contra um servidor.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, protegido), credenciais do usuário.

## Achados
- A5 (bloqueante) bin/forge_pareceres.py:370 · explorável: S1. Se a config global nomeia um ajudante de credencial não instalado, o apelido `credential-<nome>` da cópia executa na rede; já era assim na base. Zere-o com `!false` por ajudante repassado. Até lá, a linha 2 do fragmento do changelog é falsa

## Sondas
- S1 · `git_lido(c, "ls-remote", "origin", "refs/heads/develop")`, `origin` https que responde 401, global `credential.helper=ausente`, cópia `alias.credential-ausente=!isca` · espera: a isca não roda · obtido: rc 128 e a isca rodou
- S2 · `git_lido(c, "fetch", "-q", "origin", "develop")`, com a mesma config da S1 · espera: a isca não roda · obtido: rc 128 e a isca rodou
- S3 · `lista_fechada(c)`, com a mesma config da S1 · espera: a isca não roda · obtido: None e a isca rodou
- S4 · as três leituras, com `help.autocorrect=immediate` e só `alias.credential-ausent=!isca` (nome parecido) na cópia · espera: a isca não roda · obtido: a isca rodou nas três

## Detalhe dos achados
**A5** · severidade média · esforço P · dono: `tech-lead` (autor).
- **Causa:** `config_repassada` repassa o `credential.helper` do usuário. Para um valor sem `!` nem caminho absoluto, o git procura o programa `git-credential-<nome>`; se não o acha, aceita o apelido de mesmo nome, que vem da config da cópia.
- **Caminho de ataque:** quem escreve na cópia grava o apelido e aponta o `origin` para um endereço https que peça senha. Outro processo com mais acesso roda o Forge ali e executa o programa. O atacante é o mesmo do A1.
- **Precondição:** a config global nomeia um ajudante ausente na máquina. Ela não depende do atacante, mas é plausível: por exemplo, a config pessoal levada de outro sistema para um contêiner, sem o ajudante.
- **Por que bloqueia:** é defeito provado, em arquivo protegido, contra o próprio requisito do item, pelo critério que já bloqueou o A1. Não é regressão do PR: a base executa igual.
- **Também executam:** ajudante com argumento, ajudante por URL e apelido em cadeia.
- **Não executam:** ajudante instalado, `store` embutido, caminho absoluto, forma com `!` e o `credential.helper` só da cópia.

**Correção mínima**, em `config_repassada`, antes do `return` da linha 371. Para cada valor `credential.helper` ou `credential.<url>.helper` repassado, não vazio e que não comece por `!` nem `/`, tome a primeira palavra `<nome>` e acrescente:
- `alias.credential-<nome>.command` = `!false`, sempre;
- `alias.credential-<nome>` = `!false`, só se `<nome>` tiver apenas letras, números e hífen. Com sublinhado, essa forma é chave inválida, e toda leitura de rede falha antes de chegar ao servidor (medido).

Sondei esse conserto numa cópia descartável do módulo. A isca não rodou em nenhum caso, e o ajudante instalado respondeu e enviou a credencial fictícia: o git acha o programa antes do apelido.

**Teste:** as três leituras com ajudante ausente, com argumento, por URL, em cadeia e com nome parecido; mais dois legítimos, ajudante instalado e ajudante com sublinhado no nome. Mutantes: um que tire o par e um que troque `!false` por `false`.

**Changelog:** com o conserto, a frase da linha 2 fica verdadeira para as formas sondadas. Sem ele, precisaria da ressalva.

## Revalidação
Delta lido: `0200078bc..53f69a646`, no domínio só `bin/forge_pareceres.py` (três linhas em `SEM_CONFIG_DA_COPIA`).

| Achado anterior | Estado |
|---|---|
| A1, apelido de transporte liberado | Fechado: `file`, `ssh` e `https` com `!false`, inclusive em cadeia; um teste e um mutante por nome |
| A2, transporte `none` | Fechado, com teste e mutante |
| A3, chaves `http.*` da cópia | Segue aberto, fora deste PR: ideia GIT-LIDO-HTTP-DA-COPIA-LEVA-CREDENCIAL, declarado no corpo |
| A4, `branch` iniciada por traço | Segue aberto, fora deste PR: ideia PARECER-BRANCH-COM-TRACO, declarado no corpo |

- **Nenhuma forma de apelido executa mais?** Não: resta a do A5, já registrada na ideia GIT-LIDO-APELIDO-CREDENTIAL, que o conserto encerra.
- **Os legítimos respondem?** Sim: `origin` em arquivo, pela cópia e por worktree, com o commit novo presente; `origin` https até o servidor; ajudante de credencial global instalado.

**Afrouxamento real: não.** O delta só acrescenta restrição.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head: suíte (10 partes) e mutação das duas specs verdes. Pendentes só `bateria` e `catraca`, que esperam parecer e rótulo; o `catraca` em falha é de uma rodada substituída, e a mais nova passou na conferência. Rodei `GitLidoSemProgramaDaCopia` e `GitLidoSemFiltros` (25 testes, verdes). As sondas usaram repositórios e HOME temporários, servidor local e isca que só cria um arquivo; só o git 2.53.0 foi exercitado. Sem varredura de segredo: `gitleaks` não está no PATH.
- ci: 53f69a646735fdec0967ff7b32c9f64057ebe050 verde
