---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: d327d4309e61f874cca6ad1d486e01194794d29c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: `git_lido` sem programa da config da cópia (PR 1689, E1.3588, volta 2)

**Reprovado**: o A5 fechou só em parte. As formas pedidas na volta anterior não executam mais. Mas um ajudante ausente com ponto no nome, como `manager.exe`, ainda leva ao apelido da cópia nas três leituras. A minha correção anterior tinha a mesma falha: ela também deixava o ponto de fora.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, protegido), credenciais do usuário.

## Achados
- A5 (bloqueante) bin/forge_pareceres.py:380 · explorável: S1. Ajudante global ausente com ponto no nome: `alias.credential-manager.exe` é chave válida e não é zerada, e a isca da cópia executa na rede. Também com `;` colado (S2), `!git <nome>` (S3) e variável do shell (S4). Zere todo `alias.*` da cópia, em vez de deduzir nomes

## Sondas
- S1 · `ls-remote`, `fetch` e `lista_fechada`, `origin` https que responde 401, global `credential.helper=manager.exe`, cópia `alias.credential-manager.exe=!isca` · espera: a isca não roda · obtido: a isca rodou nas três
- S2 · as três leituras, global `credential.helper=ausente;`, cópia `alias.credential-ausente=!isca` · espera: a isca não roda · obtido: a isca rodou nas três
- S3 · as três leituras, global `credential.helper=!git credential-ausente`, cópia `alias.credential-ausente=!isca` · espera: a isca não roda · obtido: a isca rodou nas três
- S4 · as três leituras, global `credential.helper=$NOMEAJ`, ambiente `NOMEAJ=ausente`, cópia `alias.credential-ausente=!isca` · espera: a isca não roda · obtido: a isca rodou nas três

## Detalhe dos achados
**A5** · severidade média · esforço P · dono: `tech-lead` (autor).
- **Causa:** a linha 380 só zera `alias.<nome>` quando o nome tem letras, números e hífen. Com ponto, o git lê a chave como seção, subseção e variável; ela é válida e vale como apelido no git 2.53.0. A forma com `.command`, que o conserto acrescenta sempre, não a cobre nessa versão.
- **Caminho de ataque:** o mesmo da volta anterior. Quem escreve na cópia grava o apelido e aponta o `origin` para um endereço https que peça senha; outro processo com mais acesso roda o Forge ali e executa o programa.
- **Precondição:** a config global nomeia um ajudante ausente. O nome com ponto é plausível numa config pessoal levada de outro sistema para um contêiner. As formas S2, S3 e S4 são mais raras; o corpo do PR declara a S2 e a S4 como não cobertas e não declara a S1 nem a S3.
- **Por que bloqueia:** defeito provado, em arquivo protegido, contra o requisito do item, no trecho que este delta escreveu. A base também aceitava o apelido, então não é regressão.

**Correção mínima**, em `git_lido`, ao lado de `zerados` (linha 402): leia os nomes com `config -z --name-only --get-regexp "^alias\."`, como já se faz com os filtros; código acima de 1 devolve `(128, "")`; e passe cada nome por `--config-env=<nome>=<variável>`, com a variável valendo `!false`. O nome vem do próprio git, então não gera chave inválida, e nada depende de interpretar o valor do ajudante. O laço de `config_repassada` pode sair, com os mutantes dele; o par `remote-<nome>` e o `help.autocorrect=0` ficam como segunda camada.

Provei esse conserto numa cópia descartável, somado ao código atual: a isca não rodou em nenhuma das configurações sondadas, S1 a S4 inclusive, e `GitLidoSemProgramaDaCopia` e `GitLidoSemFiltros` seguem verdes (32 testes), com os ajudantes legítimos respondendo. Não testei a retirada do laço.

**Teste:** S1 a S4 nas três leituras. Mutantes: um que tire o zeramento e um que troque `!false` por `false`.

**Changelog:** a frase sobre o `credential-<nome>` só fica verdadeira com esse conserto.

## Revalidação
Delta lido: `53f69a646..d327d4309`, no domínio só `bin/forge_pareceres.py`.

| Ponto | Estado |
|---|---|
| A5 com argumento, por URL, em cadeia e por nome parecido | Fechado nas três leituras, com teste |
| A5 com ponto no nome, com `;` colado, com `!git <nome>` e com variável do shell | Aberto: S1 a S4 |
| Maiúscula, espaço inicial e caminho relativo | A isca não rodou |
| A3, chaves `http.*` da cópia | Segue aberto, fora deste PR: ideia GIT-LIDO-HTTP-DA-COPIA-LEVA-CREDENCIAL |
| A4, `branch` iniciada por traço | Segue aberto, fora deste PR: ideia PARECER-BRANCH-COM-TRACO |

- **O `help.autocorrect=0` é preciso e seguro?** Sim. Preciso: com sublinhado no nome, o git 2.53.0 não lê o apelido zerado, e a correção automática da cópia levaria a um parecido; o mutante que tira a opção é barrado no CI. Seguro: o zero é o padrão do git, só sugere nomes e não executa nada.
- **Sobra outra forma de apelido que execute?** Sim, as quatro das sondas. As duas que o corpo do PR declara como não cobertas (`;` colado e variável do shell) executam de fato. O conserto proposto não depende do valor do ajudante.

**Afrouxamento real: não.** O delta só acrescenta restrição.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head: suíte (10 partes) e mutação das duas specs verdes; pendentes só `bateria` e `catraca`, que esperam parecer e rótulo. As sondas usaram repositórios e HOME temporários, servidor local e isca que só cria um arquivo. Só o git 2.53.0 foi sondado; o comportamento do nome com ponto no git do CI (2.56.1, pelo corpo do PR) não foi verificado. Sem varredura de segredo nesta volta.
- ci: d327d4309e61f874cca6ad1d486e01194794d29c verde
