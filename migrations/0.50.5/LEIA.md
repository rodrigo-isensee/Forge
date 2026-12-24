# Migração 0.50.5

Acrescenta `.forge/run/versao-nova` e `.forge/run/abertura` ao `denyWrite` do sandbox nos projetos que já existem, para o agente não forjar os arquivos que a guarda de versão lê. O `forge-init` só mescla o sandbox em projeto novo, então quem já o tinha não recebia as duas entradas. Na versão, o CHANGELOG diz "requer migração".

- **O que muda:** só `sandbox.filesystem.denyWrite` do `.claude/settings.json`, e só com `sandbox.enabled` igual a `true`. As entradas que faltam vão para o fim da lista; nada do projeto é apagado nem muda de ordem, e a indentação e o fim de linha ficam. Um arquivo com lista escrita numa linha só dentro de um JSON indentado passa a ter um item por linha. Rodar de novo não muda nada.
- **O que não muda:** projeto sem sandbox segue como está; nele a guarda de versão é aviso de boa-fé, não barreira. A migração não cria os dois arquivos: quem os cria é o hook `doutor` no início da sessão (e o `forge-init`).
- **Sandbox ligado só no `.claude/settings.local.json`:** a migração não lê esse arquivo e o projeto fica sem as duas entradas; acrescente-as à mão ao `sandbox.filesystem.denyWrite` dele.
- **Sem `sandbox.allowUnsandboxedCommands` igual a `false`** (chave ausente conta como sem): a barreira tem saída, porque um comando pode rodar fora do sandbox, onde as duas entradas não valem.
- **Settings ilegível ou fora do formato** (JSON quebrado, chave repetida, tipo inesperado, algo que não é arquivo comum): fica intacto, e a atualização para com o motivo, sem gravar a versão. Corrija o arquivo, commite a correção na branch de origem e repita: a migração acrescenta as entradas.
- **Quem atualizou pela 0.50.5 já publicada:** nela esse caso só avisava, e a versão era gravada; a migração não roda de novo sozinha. Confira se as duas entradas estão no `denyWrite`; se faltarem, corrija o settings e acrescente-as à mão.
- **`.claude` ou `.claude/settings.json` como link simbólico:** a migração recusa e a atualização para. Troque o link por pasta ou arquivo comum e repita.
- **Passo da pessoa:** o sandbox pode negar a escrita no próprio `settings.json` dentro da sessão do Claude. A migração então para sem mudar o arquivo e não tenta contornar: rode `forge atualizar` no terminal, fora da sessão.
- **Antes de repetir uma atualização que parou:** volte à branch em que estava e apague a `forge/upgrade-0.50.5` (o número é o da versão-alvo), porque a atualização recusa quando essa branch já existe. Se ela ficou sem commit novo, `forge-upgrade --apagar-mesclada` a apaga e segue.
