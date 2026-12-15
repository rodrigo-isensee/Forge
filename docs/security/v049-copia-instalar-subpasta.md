---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-instalar-subpasta
commit: 8f230903d661a8246ebb487a361acdc45c42238b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2370, PR 1531, corte C5 do COPIA-LEVE-DISCO)

Gatilhos: controles do Forge (`bin/forge-copia`), segredos e configuração (o `.env` do projeto e o arquivo de configuração do gerenciador de pacotes no home ficam ao alcance da instalação), execução de código de dependência de terceiros na cópia.

- ci: 8f230903d661a8246ebb487a361acdc45c42238b verde

## Achados
- A1 (bloqueante) stacks/node-react/instalar.json:1 · o comando novo de `por_lockfile` roda por padrão os scripts de instalação de todas as dependências, sem lista permitida, contra stacks/node-react/seguranca.md:15; prova S1. Correção: acrescentar `--ignore-scripts` a esse argv, o teste que o exige e a linha do pronto.md. explorável: S1

## Sondas
- S1 · cópia com `web/` tendo o lockfile do segundo gerenciador e uma dependência local cujo script de pós-instalação grava `$MARCA`; `instalar(copia)` do Revisar-sha · espera: instala sem rodar o script · obtido: rc 0 e `$MARCA` gravado; com `--ignore-scripts`, não gravado

## Detalhe dos achados
**A1.** Evidência: `stacks/node-react/instalar.json:1` (`por_lockfile` do lockfile novo), chamado por `bin/forge-copia:339` (`subprocess.run(cmd, cwd=pasta, env=env_sem_credencial())`). O requisito violado é o da própria stack, `stacks/node-react/seguranca.md:15`: scripts de instalação das dependências só por lista permitida. O comando que já existia (o primeiro gerenciador, nas versões atuais) cumpre isso por padrão. O comando novo não tem lista e roda todos.

Caminho de ataque: quem ataca é o autor de um pacote comprometido, direto ou transitivo, no lockfile do projeto. É a classe dos vermes de cadeia de suprimentos que se espalham por script de pós-instalação. O `forge-copia clone --instalar` roda sozinho, ao criar a cópia, sem decisão de ninguém. O script roda dentro do sandbox com o ambiente sem variáveis de credencial (`env_sem_credencial`), mas ainda alcança:
- o `.env` do projeto: a cópia fica em `.forge/wt/<item>`, dentro do checkout principal; o `deny Read(.env)` vale só para a ferramenta Read, não para processo do Bash;
- o arquivo de configuração do gerenciador no home, com o token de publicação, que não está no `denyRead` do modelo (`templates/projeto/.claude/settings.json:32`);
- as outras cópias graváveis do mesmo projeto.

A saída de rede vai para o registro do gerenciador, liberado em `allowedDomains`, e só fica fechada a outros destinos com `strictAllowlist`, que o repositório não garante (ADR 0009, andamento da seção 5). Com o token achado, o pacote publica a si mesmo. Esse é justamente o mecanismo de propagação desses vermes. Ganho do atacante: segredo de integração do projeto e token de publicação.

Por que conta mesmo que o código das dependências já rode nos testes: o script de instalação roda também nas dependências que nunca são importadas (ferramentas, dependências opcionais e transitivas), e roda antes de qualquer passo do agente.

Severidade: média. Pede um pacote comprometido, mas a classe é frequente, e o impacto é vazamento de segredo e propagação.

Correção mínima (esforço P), dono `tech-lead` (autor do C5), com a opinião do dono da stack (E1.2371):
1. em `stacks/node-react/instalar.json:1`, o argv de `por_lockfile` passa a terminar com `--ignore-scripts`;
2. o `Instalar.test_todo_instalar_json_usa_modo_congelado_ou_hash_e_detecta_o_lockfile` (ou o `Subpasta.test_node_react_instala_o_package_lock_com_npm_ci`) passa a exigir a flag, com um mutante em `tests/mutantes/v049-copia-instalar-subpasta*.json` que a remove;
3. a linha 17 do `stacks/node-react/pronto.md`, que o A1 do review já manda reescrever, diz que nesse caminho os scripts das dependências não rodam. O projeto que precisa do build de um pacote nativo o pede explicitamente, pacote a pacote, com o subcomando de reconstrução do gerenciador. Essa lista é a permitida.

A flag também pula os scripts do próprio projeto, como o preparo dos hooks e a geração de código. Eles são do repositório, e o agente os roda quando precisa.

## Ataques do C5 (linha C5 da tabela de ataques do desenho)
Conferidos no código e nos testes. Rodei `python3 -m unittest tests.test_forge_copia.Subpasta tests.test_forge_copia.Instalar` com ambiente limpo: 27 testes, OK.
- Lockfile ou subpasta por link, para fora ou mais fundo: `bin/forge-copia:303` só conta o arquivo cujo caminho real é igual ao literal sob o `realpath` da cópia, e `bin/forge-copia:302` lista só as entradas diretas da raiz (profundidade 1). Testes: `Subpasta.test_subpasta_que_e_link_para_fora_nao_instala`, `test_subpasta_link_para_mais_fundo_nao_instala` e `test_lockfile_que_e_link_nao_conta`. A janela entre a checagem e o `run` não tem atacante, porque a cópia acabou de ser clonada pelo próprio processo.
- `..` pela spec: `bin/forge-copia:326` invalida a entrada de `detecta` com barra.
- Dois lockfiles: ordem fixa e só o primeiro, com aviso dos outros (`bin/forge-copia:304`). Uma subpasta de exemplos ou fixtures que venha antes na ordem alfabética pode ser a escolhida. Isso é conteúdo do próprio repositório, não ataque. Com o A1 corrigido, o efeito fica só funcional.
- Nome de pasta com shell: argv sem shell, com `cwd=pasta` (`bin/forge-copia:339`), e `argvs` (`bin/forge-copia:311`) exige lista de textos. O teste é `Subpasta.test_nome_de_pasta_com_shell_nao_executa`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda S1 (instalação real, sem rede, com dependência local) e os testes das classes `Subpasta` e `Instalar`. O primeiro gerenciador não está no PATH desta estação, por isso não conferi o comportamento dele aqui. Fica fora do delta e vira cartão: com versão antiga desse gerenciador, o comando que já existia também roda os scripts das dependências.
