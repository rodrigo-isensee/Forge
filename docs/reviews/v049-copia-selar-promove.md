---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049-copia-selar-promove (PR 1658, E1.3338)

## Achados
- A1 (bloqueante) bin/forge-copia:726 · Reproduzido: instalação com `NODE_ENV=production` é promovida sem a dependência de dev, e a cópia seguinte, sem a variável, a recebe como modelo conferido e fica sem o pacote. critério mudou: no P2b nada era promovido; aqui a falha chega às outras cópias.
- A2 (recomendado) bin/forge-copia:861 · Reproduzido: com `deps/<chave>` ocupado, `--selar --seco` diz `promoveria` e `--selar` diz `recusada`. A ajuda promete dizer o que faria. Faça o `--seco` olhar destino e âncora com `ha`, sem criar pasta.
- A3 (recomendado) bin/forge-copia:808 · Reproduzido: se a marca `.uso` falha depois do rename da âncora, a saída diz `recusada` com o modelo já ancorado e em uso. Trate a falha da marca à parte: `promovida` com aviso.

## Sondas
- S1 · stack node-react real, `NODE_ENV=production`, `--instalar`, `deps --selar`, cópia nova sem a variável · espera: `recusada`, ou cópia nova com `isarray` (dev) · obtido: `promovida`; cópia nova "veio do modelo conferido", só com `is-number`
- S2 · `deps/<chave>` como pasta vazia, `deps --selar --seco` e depois `deps --selar` · espera: os dois recusam · obtido: `promoveria` e depois `recusada: o modelo ou a âncora da chave já existe`
- S3 · `<chave>.uso` como pasta, `deps --selar` · espera: `promovida` · obtido: `recusada: ilegível (IsADirectoryError)`, com a âncora final e o modelo presentes

## Parecer
Reprovado, por um bloqueante (A1). A mecânica da promoção (P2.4, P2.7, P2.8 e P2.9) está correta.

### SUBCONJUNTO-JSON-DOIS-SENTIDOS: tem de conferir nos dois sentidos antes de promover
- **O defeito.** `confere` só pergunta se o que foi instalado está no lockfile, nunca se o que o lockfile pede foi instalado. A chave não cobre a diferença: `NODE_ENV` não entra em `componentes`, e `env_sem_credencial` a repassa ao `npm ci`. Pela leitura, `npm_config_omit` e o `omit` do `.npmrc` do usuário seguem o mesmo caminho; não os sondei.
- **Por que bloqueia agora.** No P2b o resultado era só uma linha de texto, e antes dele a instalação parcial ficava na cópia que a fez. Com este PR ela vira o modelo imutável da chave. O caso cumpre o critério de reversão do próprio PR: um teste que usa a dependência de dev passa com a instalação própria e falha com o modelo.
- **O que limita o dano.** Até o P3, o `deps --selar` só roda à mão. Isso reduz o alcance, mas o defeito está na função que esta entrega cria.
- **Não é defesa contra o agente.** Quem forja a espera forja também um `.package-lock.json` completo. O ganho é contra instalação incompleta; o mérito de segurança é do `security-engineer`.
- **A igualdade simples não serve.** Num `npm ci` normal faltam no instalado a entrada raiz (`""`) e o opcional de outra plataforma (medido com `fsevents`, `optional: true`, `os: ["darwin"]`). O sentido que falta deve recusar toda entrada do lockfile ausente do instalado, fora essas duas classes.
- **Onde pôr a tolerância.** Ela é própria do npm, então deve ser declarada no `instalar.json` da stack, e não escrita no `forge-copia` (ADR 0001). O formato do campo se fecha com o `software-architect`. Tolerar todo `optional` deixaria passar o opcional desta plataforma que falhou ao instalar; prefira comparar `os` e `cpu`.
- **Testes pedidos.** Entrada de dev ausente recusa; `packages` vazio com lockfile não vazio recusa; raiz e opcional de outra plataforma ausentes promovem. Um mutante por guarda nova.

### `--seco` com destino ocupado: é defeito desta entrega, sem bloquear
Antes deste PR não havia promoção, logo não havia divergência; ela nasce aqui, e o corpo do PR a declara. Fica `recomendado` porque só o texto erra: nada é escrito, e a promoção real recusa. Como o PR já volta ao autor pelo A1, cabe na mesma volta.

### Ataques conferidos
- **P2.4: cumpre.** A âncora sai de `lista`, devolvida por `conferir_espera` depois da comparação, e nenhum `manifesto()` roda depois do rename. O teste muda o arquivo entre os dois passos: a âncora fica igual à lista, e a cópia seguinte instala a própria.
- **P2.7: cumpre a parte deste corte.** `ha` usa `lstat`, então pasta vazia, link, link quebrado e arquivo recusam, e a âncora existente não é trocada. A âncora órfã é do P4, como diz o desenho. A corrida entre o `lstat` e o rename está aceita no desenho, sem modelo do agente aceito.
- **P2.8: cumpre a parte deste corte.** A ordem é `.novo`, rename da espera, rename da âncora, com morte simulada nos três passos. Nenhuma âncora nasce de `deps/`. Apagar o modelo sem âncora é do P4; até lá a chave fica presa e a cópia instala a própria.
- **P2.9: cumpre.** `EXDEV` recusa sem copiar, a `.novo` da rodada sai e a rodada seguinte promove.

### Checklist
- **Forma.** Funções pequenas, nomes claros, sem duplicação. `conferir_espera` devolve lista ou texto, o que se lê bem com o `isinstance` do único chamador.
- **Tamanho (H1).** `git diff --numstat` contra a base, em `bin/`: 85 + 19 = 104 linhas, um comportamento.
- **Testes.** À mão, só as classes `Promover` e `Selar`: 39 testes, OK. Os mutantes ficaram para o CI, com os sete jobs `mutação (specs do diff)` verdes.
- **Commits.** Um `test(copia)` com os ataques e depois um `feat(copia)`, em português. O fragmento do changelog está presente.
- **Reversão e mecanismo novo.** O PR traz o critério de reversão e "Por que o existente não basta".

- ci: 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff verde
Do `gh pr checks 1658`: tudo concluído e verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.
