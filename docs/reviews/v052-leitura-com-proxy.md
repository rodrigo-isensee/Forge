---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-leitura-com-proxy
commit: 1c14a5f5a104ac2e03dab8a88aa36fe8dd58d4f4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 2022 (E900.1199)

## Parecer
Aprovado, sem achados. A leitura do `origin` passa a aceitar do ambiente do git só `http.proxy` e `http.proxyAuthMethod`, gerais ou de um endereço. O resto do ambiente segue descartado, e o `origin` que não responde segue recusado.

afrouxamento real: não. Há um caso que deixa de recusar, declarado no PR: o `origin` que só responde pelo proxy do ambiente do git. O controle não fica mais fraco: o endereço lido e a conferência do certificado são os mesmos, a falta de resposta ainda recusa, e quem define o ambiente já escolhia o proxy pela variável `https_proxy`.

### Só as duas chaves passam?
Sim.
- A lista é positiva e fechada nas duas pontas. O teste confere, nas duas formas do ambiente (`GIT_CONFIG_COUNT` e `GIT_CONFIG_PARAMETERS`), que endereço, credencial, programa, TLS, cabeçalho, cookie e `include` ficam fora.
- Quem interpreta o ambiente é o próprio git, não um analisador novo. A cópia e os arquivos do usuário ficam fora dessa leitura.
- As outras `GIT_*` seguem removidas no `git_lido`: a função nova usa as `GIT_CONFIG_*` só no comando que lê as chaves, e devolve pares, não o ambiente.
- O valor segue por variável de ambiente, nunca na linha de comando.

Sonda só com o git, com os mesmos argumentos da função:

| Entrada | Resultado |
|---|---|
| nome da chave em caixa mista | passa, normalizado |
| quebra de linha no valor | um par só; não cria outra chave |
| quebra de linha no nome, contagem inválida, parâmetros malformados | o git recusa (128) sem nenhum par: vale o comportamento anterior |
| `http.proxySSLCert`, `http.proxySSLCAInfo`, `http.curloptResolve`, `http.<x>.proxy.extraHeader`, `core.gitProxy`, `remote.origin.proxyAuthMethod` | nenhuma passa |

### A recusa e a mensagem
A condição que recusa não mudou. O texto agora diz "as variáveis GIT_* (menos o proxy)", o que confere com o código. O mutante LSR-M5 acompanha o texto, e a mutação dessa spec passou no CI.

### Desenho e tamanho
A função nova é curta, com um propósito, e entra no ponto que já repassava a config do usuário, depois dela: vence a do ambiente, como no git. São 17 linhas novas de código e um comportamento só. O critério de reversão está no PR.

### Testes
Os 7 casos usam proxy e `origin` locais. O caso sem a chave recusa, o que mostra que o proxy de mentira exige mesmo o método. São 11 mutantes declarados, um ou mais por parte da guarda.

### Limites
- O fechamento real não foi rodado, como o PR já declara.
- A sonda não importou o módulo da branch; o comportamento da função foi visto só pelos testes.
- A junção com a `develop` de hoje sai sem conflito; a árvore junta não foi testada aqui.

### Provas
- `python3 -m unittest tests.test_leitura_com_proxy -v` no commit revisado: 7 testes, `OK`.
- Suíte e mutação: as do CI do commit revisado, com as duas specs do diff verdes. Não foram rodadas aqui.

- ci: 1c14a5f5a104ac2e03dab8a88aa36fe8dd58d4f4 verde
