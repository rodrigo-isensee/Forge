---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-release-0500b
commit: f3bb4bd07093c49b56df4ca0d215586025facabb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: release-0.50.0 (E2.4, leva contra a main)

A leva vai de `origin/main` (0197158e, a 0.49.9) até e20d66f6, a junção da marca do PR 1544. São 22 PRs da develop mais a marca, com 207 commits e 203 arquivos. Um parecer só para a leva inteira.

Gatilhos: hook (`hooks/conformidade.py`, PR 1534), workflow do CI (`pareceres.yml` novo, PR 1501), controle de portão (`forge-check` checks_ruins, selo do brief de volta, `parecer delta --repo`, `brief gerar --codigo-em`; `tests/catraca.py`), escrita e apagamento fora da cópia (`forge-copia varrer --enviadas`, modelo de dependências, atalhos `jarvis` e `jarvis-forge`), instalação de dependências (`--instalar` em subpasta), regras afrouxadas rotuladas (tabela do PR 1544).

- ci: e20d66f61476606ecb5ceeed0ebd652317f9cba6 verde (push na develop, run 49695101708, CI success). O PR 1544 tem `bateria` em SUCCESS no head c66f73ac. A suíte inteira fica para o CI do PR dos pareceres (E3.1), e este parecer não afirma esse CI.

## O que li
- Os 23 pareceres de segurança da leva (os 22 dos PRs e o da marca, `docs/security/release-0.50.0.md`) estão em `aprovado`. Os `recomendado` que ficaram abertos começam todos por `não explorável:` e seguem em cartão: v049-copia-deps-modelo A3 e A4, v049-copia-medida-tamanho A1 e v049-papel-sem-bash-texto A1. Não há bloqueante aberto. O A1 do parecer da marca (a coluna "Declarado no PR" omitia o `R-CONFORMIDADE` dos títulos de 1505 e 1512) foi corrigido no corpo do PR 1544, que agora os cita.
- `.github/workflows/pareceres.yml:17-68` (PR 1501) dispara pelo evento `status`, sem checkout nem código do PR. O workflow tem `contents: read`, e o job ganha `actions: write` (`:38`), usado só no rerun. Os valores do evento entram por `env:` e nunca são interpolados no script. O contexto passa por uma lista fechada; o PR é filtrado por head e base deste repositório, e o run, pelo `head_repository`. O id do job só passa se for numérico, antes do único POST (`:68`). Um status forjado por quem já tem escrita só provoca a releitura do job, e o veredito continua no script da catraca. O custo do run extra fica com o devops (E2.3).
- `hooks/conformidade.py:1216` e `:4263` (PR 1534): só passa a ajuda pura (`--help`/`-h` sozinha) de `forge atualizar`, de `forge voltar-versao` e dos dois binários, e só quando o comando começa pelo próprio programa. Com lançador (`env`, `nohup`, `xargs -I --help`), ajuda mais outra opção, encadeamento ou `forge -h atualizar`, a recusa continua. Conferi que `bin/forge-atualizar:296` e `bin/forge-voltar-versao:93` saem antes de agir quando recebem `-h`/`--help`, e que o despachante `bin/forge` só repassa os argumentos. Rodei `tests.test_conformidade_verde` (AjudaDaAtualizacao e SoAjudaPelaFuncao): 5 testes OK.
- `bin/forge-check:1813` (PR 1509): a perna sem sufixo só conta dentro do mesmo workflow e passa pelo mesmo `bucket == pass`. Para forjá-la, seria preciso mudar o `ci.yml` no próprio PR, o que já é gatilho revisado.
- `bin/forge-check:10393` (PR 1536): sem `--ref` e sem `Volta-de:`, nada muda. O achado do brief de volta nunca sai pelo formato, e a sonda sem par no parecer lido da ref é recusada.
- `bin/forge-check:5052-5054` (PR 1533): com dois repositórios, nenhum teste do QA é dispensado, o aceite `riscos-aceitos` é lido só da `--raiz` dos documentos e o repositório declarado não faz fetch com a config dele. `bin/forge-check:11799` (PR 1511): o `--codigo-em` exige um caminho absoluto, na forma fechada, que seja o topo de um git cujo `.git` comum não é o de controle. O brief sem a opção não muda.
- `tests/catraca.py:2545-2558` (PR 1512): o parecer que aprova volta a exigir a publicação da conta dona. Sem `--publicacoes`, ou com o arquivo ilegível, a falha é fechada. O passo do CI (`.github/workflows/ci.yml:745`) passa o arquivo. A mudança aperta a regra.
- `bin/forge-copia:690-735` (PR 1500): o `--enviadas` só solta a cópia limpa cujo HEAD, refs locais e reflog estão num ramo vivo do `ls-remote` de agora. A cópia com PR aberto (pela branch, pelo HEAD ou pelo nome) e a de promoção ficam. Se o `ls-remote` ou o `gh` falham, o modo aborta sem apagar nada, e o registro em `limpeza.jsonl` (`O_NOFOLLOW`) é gravado antes de apagar. `scripts/jarvis:129` e `scripts/jarvis-forge:123` (PR 1513) rodam o modo depois do `--apagar`, dentro do mesmo teto e com a ferramenta do plugin por `python3 -I`.
- `bin/forge-copia:406-421` (PR 1535): o modelo de dependências mora numa pasta que o sandbox escreve. Por isso é conferido contra a âncora em `XDG_STATE_HOME`, fora do sandbox (manifesto com tipo, modo, tamanho, mtime, sha256 e alvo de cada link), e nunca contra o próprio modelo. O `.novo` trocado durante o clone é recusado pelo inode. Sem âncora, a cópia instala a própria dependência. `bin/forge-copia:508` (PR 1531): roda na pasta do primeiro lockfile, na raiz ou numa subpasta direta e sem link, com o ambiente sem credencial. O lockfile novo da stack instala sem scripts de instalação, o que aperta.
- `bin/forge-fechar` (PR 1504): `--raiz-pedidos` vazio ou começando por `-` é recusado, e o valor vai como um argumento só, pelo array. Os PRs 1497, 1499 e 1502 (`forge_voltas.py`, `placar-mutacao.py`, `forge_disco.py`) são só medida e leitura. O `bin/forge-init` só passou a pôr `.forge/deps/` e `.forge/wt/` no ignore.
- Segredos: varri o diff da leva pelas formas de token de forja, chave de nuvem, chave privada e token de chat, sem nenhuma ocorrência. O shellcheck passou limpo em `scripts/jarvis`, `scripts/jarvis-forge` e `bin/forge-fechar`.

## Regras afrouxadas (tabela do corpo do PR 1544)
- PR 1505, `R-SEGURANCA` (e `R-CONFORMIDADE` no título): confirmo. `docs/regras/R-SEGURANCA.md:15` manda a sugestão de privacidade sem ataque ao dono como `(negocio)`, em vez de corrigi-la antes do merge. O bloqueante com caminho de ataque não muda. Segue a decisão do dono de 14/12 23:38.
- PR 1513, LIMPEZA-AO-FIM-DO-ITEM: confirmo. O fechar dos atalhos apaga também a cópia enviada, sem que alguém olhe a lista. O que sai está inteiro num ramo vivo do origin e fica registrado em `limpeza.jsonl`. É risco aceito pelo dono (D3, 14/12 14:25).
- PR 1534, `R-CONFORMIDADE`: confirmo. É só a ajuda pura, como descrito acima, e a ação real continua com a pessoa.
- PR 1536, `R-CONFORMIDADE`: confirmo. O selo do brief de volta com `--ref` deixa de barrar a linha de sonda ou de achado pareada com o parecer da ref. Segue a decisão do dono de 15/12 16:32 (opção A).
- PRs 1497, 1499, 1500, 1501, 1509, 1511, 1512, 1531, 1532 e 1533: nenhum afrouxamento de fato, como a tabela diz. O 1512 e o 1531 apertam. Os PRs sem rótulo (1502, 1504, 1506, 1535, 1537, 1538, 1539, 1541) não tiram guarda nem exigência. A tabela não esconde regra afrouxada.

## Riscos aceitos e ferramentas
Não há risco aceito novo: os afrouxamentos estão rotulados e seguem as decisões do dono, e o PR `homolog` → `main` os leva na tabela. Ferramentas usadas: git, gh (leitura) e shellcheck. Faltam no PATH a ferramenta de segredos, a de dependências, o SAST e os linters de workflow; é uma lacuna, que os passos do CI cobrem.

## Parecer
Aprovado: a leva não abre caminho de ataque novo até o merge e não afrouxa portão além do que o dono decidiu e o PR 1544 declara.
