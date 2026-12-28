---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-recusa-veredito-trocado
commit: 3c5bf66d7781ee1125b06f735c572b87361cc881
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4227, PR 1890, revalidação depois da volta E1.4222)

- ci: 3c5bf66d7781ee1125b06f735c572b87361cc881 verde

Delta lido: de e00b2d345c6189eddb9ff766ef2984101b9d64fe a 3c5bf66d7781ee1125b06f735c572b87361cc881, pelo `forge-check parecer delta`: `bin/forge_pareceres.py`, `tests/test_forge_pareceres.py`, três specs em `tests/mutantes/` e o fragmento de `changelog.d/`, mais o corpo do PR. No CI do head, as dez partes da suíte e a mutação das três specs estão verdes; esperam só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Parecer
Aprovado, sem achado novo. Nenhuma grafia do cabeçalho que o `publicar` aceita deixa um reprovado virar aprovado no mesmo commit.

- **Por que fecha a classe, e não só as grafias achadas:** o `publicar` só grava com o `branch:` que o `forge-check` lê igual ao nome do PR. O leitor de `bin/forge_pareceres.py:220` agora corta o cabeçalho na mesma linha e apara o valor do mesmo modo. Então, para um reprovado publicado, ele lê a mesma branch ou não lê nenhuma, e sem `branch:` a recusa conta como da mesma.
- **Prova por sorteio:** 400 mil cabeçalhos com brancos comuns e Unicode, aberturas e fechos variados e `branch:` falso no cabeçalho e no corpo; 112.290 passam no `ler_frontmatter` com a branch, o tipo e o veredito certos. Lidos como de outra branch: 14.777 com o leitor anterior, nenhum com o novo. A sonda compara os leitores; o caminho pelo comando é o dos testes, com o `gh` falso.
- **Parecer hoje aceito que passa a recusado:** confirmado, e só no caso construído que o corpo descreve. No sorteio, cinco casos, todos com o fecho `---` com branco sobrando e o campo certo no corpo antes de outro `---`. Neles o campo do cabeçalho não era lido (sem espaço comum depois dos dois pontos), o que também é não bater com o status. O erro é para o lado seguro, e republicar com o cabeçalho limpo resolve.
- **Parecer hoje descartado que passa a valer:** só o que difere por branco. No sorteio, nenhum deles tinha commit, branch, pedido, tipo ou veredito que o `forge-check` lesse diferente do status. O reprovado com branco sobrando também passa a valer como reprovado.
- **Testes:** as sete grafias passam pelo comando, pela leitura e pela comparação direta com o `ler_frontmatter`, com a contagem afirmada; há teste de que campo de fato diferente segue recusado e de que outra branch com branco sobrando segue sendo outra.
- **Spec de outro pedido (`tests/mutantes/v0481-f1-parecer-fora-2.json`):** a troca do `pedido` não tira prova de ninguém. Os oito mutantes, as guardas e os testes são os mesmos; só o trecho da linha mudada foi realinhado, com a mesma troca. Com o `pedido` antigo, os ids dela repetiam os de quatro outras specs, e a conferência recusa id repetido na spec que o diff toca. O nome novo é o do arquivo, e a mutação dela passou no CI. As duas specs irmãs seguem com o `pedido` antigo, intactas.
- **Spec nova (`tests/mutantes/v049-publicar-veredito-2.json`):** leva o mutante que passava de oito, sem alteração (resolve o A1 da rodada anterior), e cobre as duas partes da leitura mudada. `forge-mutante --conferir` acha todos os trechos no lugar.
- **Corpo do PR:** bate com o código. O A2 da rodada anterior (frase na ADR 0019) era recomendado e está declarado em "Fora deste PR".

afrouxamento real: não. Aprovar um commit reprovado fica mais difícil. A leitura (`ler`, `vigentes` e a catraca) passa a aceitar branco sobrando no cabeçalho, inclusive em `afrouxa: não`, mas o sha256 do comentário, a conta, o registro e a igualdade de cada campo seguem exigidos: só deixa de contar o branco, que não muda o que o revisor escreveu. O rótulo é pedido porque `bin/forge_pareceres.py` é arquivo de controle.

Testes rodados aqui, só em `tests/test_forge_pareceres.py`: as classes `VereditoTrocado` e `Frontmatter`, o teste do comando com as sete grafias e três da leitura; 22 testes, OK. A suíte e a mutação são as do CI. Nenhuma publicação real testou a recusa.
