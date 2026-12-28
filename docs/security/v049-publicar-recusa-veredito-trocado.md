---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-recusa-veredito-trocado
commit: e00b2d345c6189eddb9ff766ef2984101b9d64fe
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: PR 1890, publicar recusa aprovar o commit já reprovado (E1.4217)

**Veredito:** reprovado por um defeito provado. Um espaço a mais na linha `branch:` do parecer reprovado faz a guarda nova tratá-lo como de outra branch, e o aprovado sai no mesmo commit. A correção é pequena. Reprovar continua sempre possível.

afrouxamento real: não. A mudança só acrescenta uma recusa antes da gravação do aprovado. O reprovado segue o caminho de antes, e a leitura da conferência não muda. O defeito A1 deixa passar o que a `develop` já deixava. O rótulo é pedido só porque o arquivo é de controle.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, publicação do veredito dos portões).

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:521 · o `branch:` do reprovado é lido sem tirar espaços, e o `forge-check` os tira: com espaço ou tab a mais, o reprovado publica, conta como de outra branch e o aprovado sai no mesmo commit (S1 a S4). Ler com a mesma regra do `ler_frontmatter` e testar as 4 grafias.
- A2 (recomendado) bin/forge_pareceres.py:551 · sem trava entre a leitura e o status (linha 563): o reprovado publicado nesse intervalo fica sob o aprovado, e os dois saem com sucesso. Trava de arquivo na pasta de controle, só para aprovar, ou reler os statuses depois de gravar e regravar falha.

## Sondas
- S1 · reprovado com `branch: <branch> ` (espaço no fim), depois aprovado normal, por `parecer publicar` · espera: aprovado rc=1 · obtido: aprovado rc=0, statuses success sobre failure
- S2 · reprovado com `branch:  <branch>` (dois espaços), depois aprovado normal · espera: aprovado rc=1 · obtido: aprovado rc=0, statuses success sobre failure
- S3 · reprovado com `branch: <branch>` e tab no fim, depois aprovado normal · espera: aprovado rc=1 · obtido: aprovado rc=0, statuses success sobre failure
- S4 · reprovado com o fecho `--- ` (espaço no fim) e, no corpo, `branch: citada` antes de outro `---`, depois aprovado · espera: aprovado rc=1 · obtido: aprovado rc=0, statuses success sobre failure

## Detalhe dos achados
**A1, severidade média, esforço P, dono: tech-lead (autor do PR).** Há dois leitores do frontmatter. O `ler_frontmatter` do `forge-check` (`bin/forge-check:267`) tira os espaços do valor e aceita o fecho `---` com espaço; é ele que valida o parecer e acha o PR. O `frontmatter` de `bin/forge_pareceres.py:220` não faz isso, e o `de_outra_branch` compara o valor cru com a branch.

- Caminho: o revisor grava o reprovado com um espaço invisível na linha `branch:`. O comando publica com rc 0, e nada avisa. Depois o mesmo papel publica o aprovado no mesmo commit, sem revisão nova. O status mais novo do papel passa a sucesso, com o texto do aprovado bem formado. Não precisa de má-fé, só de um espaço.
- Correção mínima: em `de_outra_branch`, ler o `branch` do comentário com as regras do `ler_frontmatter` (valor sem espaços nas pontas, fecho `---` com espaço aceito). Na sonda, trocar só esse leitor fez as quatro grafias recusarem com rc 1; o caso de controle e o `branch:` sem espaço já recusavam.
- Não recusar o reprovado por causa da grafia: isso tiraria o freio do revisor.

**A2, severidade baixa, esforço P, dono: tech-lead.** Sonda: o reprovado inteiro publicado entre a leitura do aprovado e o comentário dele. O resultado foi `success` sobre `failure` e o agregado `success` com só esse papel exigido. Pede duas sessões do mesmo papel, com vereditos opostos, no intervalo de poucas chamadas à API. A `develop` já permitia o mesmo, em qualquer ordem. Por isso não bloqueia. Se a escolha for a trava, o reprovado não pode esperar por ela sem prazo.

## O que foi conferido e está certo
- **Status antigo sob outro mais novo:** a guarda percorre todos os statuses do papel. Teste `test_reprovado_antigo_sob_um_aprovado_mais_novo`.
- **Mais de uma página:** a leitura pede todas as páginas. Teste `test_troca_na_segunda_pagina`.
- **`riscos-aceitos` depois de reprovado:** recusado como o aprovado.
- **Leitura que falha, status ilegível, comentário apagado ou editado:** o aprovado é recusado sem gravar nada.
- **Reprovar sempre:** a guarda só roda para veredito de aprovação. Se a leitura dos statuses falha, o status do papel fica em falha, o agregado em `pending`, e o comando sai com recusa depois de gravar.
- **Publicação interrompida antes do status:** a linha do registro é gravada antes (linha 560). Pela leitura do código, a conferência do PR recusa o registro sem status (M4.1). Não rodei esse caso.
- **Mesmo commit em outra branch:** segue aceito, como declara o PR e como já faz a conferência da entrega. No PR reprovado, o status vindo do outro PR não vale, porque o comentário é de outro PR (M6.1); visto no código, não rodado.

## Provas e ferramentas
- CI de e00b2d345c6189eddb9ff766ef2984101b9d64fe: na leitura do PR nesse head, os jobs de suíte, mutação, bateria e instalação estavam concluídos e verdes. Depois entrou só o parecer do review (9bc0138b6), e o CI desse head ainda rodava.
- Testes novos do PR rodados aqui: 15, todos verdes. As sondas usam o `gh` falso dos testes; nada foi publicado no GitHub por elas.
- Faltam no PATH a ferramenta de segredos, o SAST e o linter de segurança de workflows; a lacuna fica com os passos do CI.
- Riscos aceitos: nenhum.
