---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rede-neutra-resto
commit: 046a2774df333940fae0af10f7b6d047728f9c6b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1017 (PR 1994)

Gatilhos: controle do Forge (atualização do projeto e abertura pelo atalho, que rodam fora do sandbox)

- ci: 046a2774df333940fae0af10f7b6d047728f9c6b verde

Resumo: nas duas ferramentas, a busca da develop usa a rede do usuário. Nas sondas da classe, nenhuma chave de programa, proxy ou verificação do https posta só na cópia valeu na busca. Sobra um ponto sem caminho de ataque (A1). O que o autor deixou aberto não segura o PR.

afrouxamento real: não. A mudança só acrescenta recusas e troca a origem das chaves de rede. Nenhuma conferência saiu, e as specs de mutação antigas só acompanham as linhas que mudaram.

## Achados
- A1 (recomendado) bin/forge_sempre_atual.py:60 · não explorável: `fetch.bundleURI` da cópia ainda leva a busca a um segundo endereço; a develop sai certa, e quem grava a chave já escolhe o `origin` no mesmo arquivo. Incluir a chave no padrão que recusa a troca de endereço, com a mensagem ajustada.

## Sondas

## Detalhe dos achados
Lido: o diff de `9466a7606..046a2774d` nas duas ferramentas, o teste novo, as specs de mutação e a função comum de rede, que não muda neste PR.

**A classe inteira.** Cada chave foi posta só na cópia, em repositórios de brinquedo, com um commit novo a buscar; as mesmas sondas rodaram na base para comparar.

| Família | Resultado no head | Gravidade da sobra |
|---|---|---|
| Programas da rede, apelidos, ganchos e vigia | não rodam | nenhuma |
| Proxy, autoridade certificadora e verificação do https | valem os do usuário | nenhuma |
| Troca de endereço (`insteadOf`), direta ou por include | recusa antes da busca, com o que fazer | nenhuma |
| Grupo com o nome do remoto, mapa de branches, tags e poda | a develop certa | nenhuma |
| Cópia parcial, na abertura | busca o objeto que falta com a rede do usuário, ou não busca | nenhuma |
| Pacote de objetos (`fetch.bundleURI`) | a develop certa; o segundo endereço é contatado | informativa (A1) |
| Cabeçalho extra do https | o da cópia ainda vai ao servidor do `origin` | informativa |
| Referência simbólica local no lugar de `origin/develop` | a busca grava na branch apontada | informativa |

**A1.** Severidade informativa, esforço P, dono: o autor do PR. Já era assim na base.

**Cabeçalho extra.** A função comum o mantém de propósito, porque o CI guarda ali a credencial. Ele não troca o endereço nem o certificado.

**Referência simbólica.** Não é config: pede escrita direta nas referências do repositório, e quem a tem já move a branch sem a ferramenta. O valor gravado é o da develop do `origin`.

**Aberto 1: cópia parcial no `forge atualizar`** (`bin/forge-atualizar:288` e a mesclagem na branch do upgrade). Severidade baixa; não segura o PR. A busca usa a rede do usuário, mas o avanço local e a mesclagem que vêm depois ainda podem buscar um objeto ausente com a config da cópia. Já era assim na base, em linhas que este PR não muda. Não dá poder novo: a config do repositório principal não é gravável pelo time, e esses mesmos comandos já rodam os ganchos do projeto, o que a sonda confirmou. Vai por cartão.

**Aberto 2: o endereço do `origin` vem da cópia.** Severidade informativa; não segura o PR. A ferramenta serve a qualquer projeto e não tem um endereço esperado para comparar. Ela confia no `origin` como o git comum, e o arquivo que o guarda tem a mesma proteção acima.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff, o módulo de teste da etapa (15 testes, verde) e sondas locais em repositório, casa e remoto descartáveis, sem saída para a rede. A atualização de verdade não foi rodada. Suíte e mutação são as do CI.
