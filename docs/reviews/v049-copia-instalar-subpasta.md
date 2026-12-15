---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-instalar-subpasta
commit: 8f230903d661a8246ebb487a361acdc45c42238b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2368, PR 1531, corte C5 do COPIA-LEVE-DISCO)

## Achados
- A1 (bloqueante) stacks/node-react/pronto.md:17 · o texto diz que a instalação na cópia é só com pnpm-lock.yaml; o diff passa a instalar o package-lock.json com npm ci e a achar o lockfile numa subpasta. Doc afetada sem atualizar (definição de pronto, R-REVIEW): reescrever a linha com os dois lockfiles, a ordem fixa e a subpasta.
- A2 (bloqueante) docs/adr/0001-nucleo-neutro-e-pacotes-de-stack.md:22 · a forma do instalar.json (contrato do pacote de stack) não tem a chave por_lockfile e diz que o comando roda na cópia; agora roda na pasta do lockfile. Uma linha no mesmo PR; a ideia de 15/12 em docs/kanban/ideias.md não substitui a doc do item.
- A3 (recomendado) bin/forge-init:69 · o {{INSTALAR}} do pre-push.local lê só `comandos` e ignora por_lockfile: projeto node-react com package-lock.json recebe a dica do pnpm. Já era assim antes do C5, mas o por_lockfile cria a segunda fonte; cartão para o forge-init usar a mesma escolha.

## Sondas

## Parecer
Reprovado só pela documentação (A1 e A2). O código está correto, simples e dentro do desenho; a volta é de duas linhas de texto, sem mudar código nem testes.

**Escopo (linha C5 das tabelas de cortes e de ataques de `docs/arquitetura/copia-leve-disco.md`).** Os três ataques do desenho estão barrados e cada um tem teste de comportamento na classe `Subpasta` de `tests/test_forge_copia.py`. Link: `achar_lockfile` (`bin/forge-copia:297`) exige que o caminho real seja igual ao literal sob o `realpath` da cópia. Isso barra a subpasta-link para fora ou para mais fundo e o lockfile-link, com profundidade 1, porque só lista as entradas diretas da raiz. Dois lockfiles: a ordem fixa vale (raiz, subpastas em ordem alfabética, ordem de `detecta`), só o primeiro instala e os outros saem num aviso. Shell: argv com `cwd=pasta`, sem shell; o teste com `$(...)` e `;` no nome da pasta prova isso. Entrada de `detecta` com barra invalida a spec, o que fecha o caminho de `..` pela spec.

**A chave nova `por_lockfile` (além do título do corte).** Eu a aceito. O desenho já listava `stacks/node-react/instalar.json` entre os arquivos do C5, e a medição do C0 é de um projeto npm (`web/node_modules`). Sem detectar o `package-lock.json`, o C5 não teria efeito no caso que o motivou. O `comandos` único por stack não comporta dois gerenciadores, e abrir outra stack para o npm quebraria a ADR 0001 (stack é linguagem e framework, não gerenciador). A chave é genérica e neutra, opcional e validada (`argvs` em `bin/forge-copia`, dict de argv), e tem teste do valor inválido e do comando próprio do lockfile. O teste de modo congelado aceita `npm ci`, que é congelado pelo lockfile. Falta o contrato escrito (A2), e o `forge-init` ainda não a usa (A3).

**A pendência da ADR 0001.** Não aceito deixá-la de fora. A linha 22 da ADR é a forma do pacote de stack e foi acrescentada junto com o próprio `instalar.json` (v0476). A definição de pronto pede a doc de contrato atualizada na mesma entrega. O brief do autor (`docs/briefs/v049-tech-lead-1223.md:13`) não listava a ADR nem o `pronto.md`: a omissão vem do brief, não do autor. Mesmo assim, o item não fica pronto sem elas.

**Leitura do código.** As funções são pequenas: `achar_lockfile` e `argvs` têm um propósito cada e a docstring diz o contrato. A compreensão de `achar_lockfile` é densa, mas legível. A mudança de comportamento na raiz, em que o lockfile-link deixa de contar (antes valia `os.path.exists`), está no changelog e é a do desenho. As specs antigas foram realinhadas no mesmo commit (`tests/mutantes/v0476-stack-deps.json` e `-2.json`; classe AR-12 já registrada, sem contagem nova, porque o realinhamento foi feito). Tamanho: 30 linhas incluídas e 10 removidas em `bin/forge-copia`, mais 1 linha de JSON, dentro do teto H1. Os commits estão em Conventional Commits, um por mudança coerente.

**Fora do meu parecer, citado.** O `npm ci` roda os scripts de ciclo de vida das dependências por padrão. É execução de código de terceiros na cópia, com o ambiente sem credencial. Isso cabe à segurança (E1.2370) e ao `node-backend` (E1.2371), que avaliam o desenho da ordem e do `npm ci`; não refaço o que eles avaliam.

**Provas desta rodada.** Rodei `python3 -m unittest tests.test_forge_copia.Subpasta tests.test_forge_copia.Instalar` com ambiente limpo: 27 testes, OK. Mutação, no CI do head: as pernas de `tests/mutantes/v049-copia-instalar-subpasta.json`, `-2.json` e `-3.json` e as de `v0476-stack-deps.json` e `-2.json` passaram. A `catraca (conferência)` também passou, sem guarda do diff sem mutante. Não rerrodei a suíte; o run 49600813645 é do head 8f230903 e terminou com sucesso.

- ci: 8f230903d661a8246ebb487a361acdc45c42238b verde
